"""Opt-in Firebase Auth export/import test using a unique demo project and temp HOME."""
import json
import contextlib
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import tempfile
import time
import threading
import unittest
import urllib.error
import urllib.request
import uuid

import bp_cli as bp


def free_ports(count):
    sockets = []
    try:
        for _ in range(count):
            s = socket.socket()
            s.bind(("127.0.0.1", 0))
            sockets.append(s)
        return [s.getsockname()[1] for s in sockets]
    finally:
        for s in sockets:
            s.close()


@unittest.skipUnless(os.environ.get("BP_RUN_FIREBASE_INTEGRATION") == "1",
                     "opt-in isolated Firebase emulator test")
class FirebasePersistenceTest(unittest.TestCase):
    def test_export_on_exit_and_reimport(self):
        firebase = os.environ.get("BP_FIREBASE_BIN")
        if not firebase or not Path(firebase).is_file():
            self.fail("Set BP_FIREBASE_BIN to the installed Firebase CLI")
        with tempfile.TemporaryDirectory(prefix="bp-firebase-it-") as tmp, contextlib.ExitStack() as stack:
            root = Path(tmp)
            auth_port, hub_port, logging_port = free_ports(3)
            project = "demo-bp-" + uuid.uuid4().hex[:12]
            config = dict(emulators=dict(auth=dict(host="127.0.0.1", port=auth_port),
                                         hub=dict(host="127.0.0.1", port=hub_port),
                                         logging=dict(host="127.0.0.1", port=logging_port),
                                         ui=dict(enabled=False), singleProjectMode=True))
            (root / "firebase.json").write_text(json.dumps(config))
            env = dict(PATH=os.environ["PATH"], HOME=tmp, TMPDIR=tmp, XDG_CONFIG_HOME=tmp,
                       CI="true", NO_COLOR="1", FIREBASE_CLI_DISABLE_UPDATE_CHECK="1")
            export = root / "working"
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

            def request(path, data=None):
                req = urllib.request.Request(f"http://127.0.0.1:{auth_port}" + path,
                    data=json.dumps(data).encode() if data is not None else None,
                    headers={"Content-Type": "application/json"})
                with opener.open(req, timeout=2) as response:
                    return json.load(response)

            def start(importing):
                if importing:
                    args = bp._auth_command(firebase, export, True, project, root / "firebase.json")
                else:
                    args = [firebase, "emulators:start", "--only", "auth", "--project", project,
                            "--config", str(root / "firebase.json"), "--export-on-exit", str(export)]
                proc = subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
                stack.callback(cleanup, proc)
                ready = threading.Event()
                threading.Thread(target=bp._drain_auth_output,
                    args=(proc.stdout, [], ready.set), daemon=True).start()
                deadline = time.monotonic() + 40
                while time.monotonic() < deadline and proc.poll() is None:
                    try:
                        if not ready.is_set():
                            time.sleep(.1)
                            continue
                        request(f"/emulator/v1/projects/{project}/config")
                        return proc
                    except (OSError, ValueError):
                        time.sleep(.25)
                self.fail("Isolated Firebase Auth did not become ready")

            def stop(proc):
                self.assertTrue(bp._stop_auth_exporter(proc))
                try:
                    proc.wait(timeout=35)
                except subprocess.TimeoutExpired:
                    self.fail("Isolated Firebase export did not finish")
                self.assertEqual(proc.returncode, 0)
                self.assertTrue((export / "firebase-export-metadata.json").is_file())

            def cleanup(proc):
                if proc.poll() is None and os.getpgid(proc.pid) == proc.pid:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=10)

            first = start(False)
            email = "test-" + uuid.uuid4().hex + "@example.invalid"
            test_password = secrets.token_urlsafe(24)
            request("/identitytoolkit.googleapis.com/v1/accounts:signUp?key=fake",
                    {"email": email, "password": test_password, "returnSecureToken": True})

            def verify_sign_in():
                result = request("/identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake",
                                 {"email": email, "password": test_password, "returnSecureToken": True})
                self.assertEqual(result.get("email"), email)

            stop(first)
            second = start(True)
            verify_sign_in()
            stop(second)
            saved = json.loads((export / "auth_export" / "accounts.json").read_text())
            self.assertTrue(any(user.get("email") == email for user in saved.get("users", [])))
            third = start(True)
            verify_sign_in()
            stop(third)


if __name__ == "__main__":
    unittest.main()
