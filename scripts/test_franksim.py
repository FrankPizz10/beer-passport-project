import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import bp_cli as bp
import franksim as frank


class FrankTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "devicetypes": [{"identifier": "type18", "name": "iPhone 18 Pro Max"}],
            "runtimes": [{"identifier": "com.apple.CoreSimulator.SimRuntime.iOS-27-2",
                          "version": "27.2", "supportedDeviceTypes": [{"identifier": "type18"}]}],
            "devices": {"runtime": [
                {"name": "iPhone 18 Pro Max", "udid": "A", "state": "Shutdown"},
                {"name": "iPhone 18 Pro Max", "udid": "B", "state": "Shutdown"}]},
        }

    def test_cli(self):
        self.assertEqual(frank.parse([]), ("18pm", "test"))
        for model in frank.MODELS:
            self.assertEqual(frank.parse([model]), (model, "test"))
            self.assertEqual(frank.parse([model, "login"]), (model, "login"))
        for args in (["status", "login"], ["18p", "test"], ["unknown"]):
            with self.assertRaises(ValueError):
                frank.parse(args)
        self.assertEqual(frank.parse(["stop"]), ("stop", None))
        self.assertEqual(frank.parse(["status"]), ("status", None))

    def test_duplicate_devices_and_unknown_booted(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(frank.select(self.data, "18pm", [{"device": "A", "owner": "codex"}]), "B")
            self.data["devices"]["runtime"][1]["state"] = "Booted"
            with self.assertRaisesRegex(ValueError, "interactive"):
                frank.select(self.data, "18pm", [{"device": "A", "owner": "codex"}])

    def test_creation_requires_explicit_yes(self):
        leases = [{"device": "A", "owner": "codex"}, {"device": "B", "owner": "frank"}]
        with contextlib.redirect_stderr(io.StringIO()), patch.object(frank, "run") as run:
            with self.assertRaises(ValueError):
                frank.select(self.data, "18pm", leases, False)
            with self.assertRaises(ValueError):
                frank.select(self.data, "18pm", leases, True, lambda _: "no")
            run.assert_not_called()
            run.return_value.stdout = "new-device\n"
            self.assertEqual(frank.select(self.data, "18pm", leases, True, lambda _: "yes"), "new-device")
            self.assertEqual(run.call_args.args[0][:3], ["xcrun", "simctl", "create"])

    def test_missing_runtime_never_creates(self):
        self.data["runtimes"] = []
        self.data["devices"] = {}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaisesRegex(ValueError, "runtime"):
            frank.select(self.data, "18pm", [], True, lambda _: "yes")

    def test_seed_refuses_borrowed_or_active_services(self):
        with patch.object(bp, "_service_up", return_value=0), \
             patch.object(frank, "auth_ready", return_value=True), \
             patch.object(frank, "account_ready", return_value=False), \
             patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_component_lock", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_read_lease", return_value={"created": True}), \
             patch.object(frank.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "fixture"):
                frank.ensure_services(bp, {"server": Path("/")}, True)
            run.assert_not_called()

    def test_riley_activity_requires_verified_identity_and_api(self):
        roots = {"server": Path("/")}
        runtime = {"project": "local", "compose": "compose.yml", "postgres_port": 54329, "api_port": 3000}
        snapshot = [{"service": "api", "id": "verified-api"}]
        with patch.object(frank, "account_ready", return_value=False), \
             patch.object(frank.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "identity"):
                frank.ensure_riley_activity(bp, roots)
            run.assert_not_called()
        with patch.object(frank, "account_ready", return_value=True), \
             patch.object(bp, "_shared_runtime", return_value=runtime), \
             patch.object(bp, "_read_lease", return_value={"identity": {"compose_project": "local"}}), \
             patch.object(bp, "_compose_snapshot", return_value=snapshot), \
             patch.object(bp, "_compose_healthy", return_value=True), \
             patch.object(frank.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            run.return_value.returncode = 0
            frank.ensure_riley_activity(bp, roots)
            self.assertEqual(run.call_args.args[0], ["docker", "exec", "verified-api", "node",
                             "scripts/riley-local-activity.cjs", "--apply"])
            run.return_value.returncode = 1
            with self.assertRaisesRegex(ValueError, "could not be restored"):
                frank.ensure_riley_activity(bp, roots)
            missing = subprocess.CompletedProcess([], 1, stderr="Cannot find module '/app/scripts/riley-local-activity.cjs'")
            run.side_effect = [missing, subprocess.CompletedProcess([], 0), missing]
            with patch.object(Path, "read_bytes", return_value=b"fixture"), patch.object(frank.hashlib, "sha256") as digest:
                digest.return_value.hexdigest.return_value = "cc74f6cba467abd7e39d690ba0b4e0b5dd584d6654db42f4e675af67b93d8e2b"
                frank.ensure_riley_activity(bp, roots)
                self.assertEqual(run.call_args.args[0], ["docker", "exec", "-i", "verified-api", "node", "-", "--apply"])
                digest.return_value.hexdigest.return_value = "changed"
                with self.assertRaisesRegex(ValueError, "helper changed"):
                    frank.ensure_riley_activity(bp, roots)

        with patch.object(frank, "account_ready", return_value=True), \
             patch.object(bp, "_shared_runtime", return_value=runtime), \
             patch.object(bp, "_read_lease", return_value={"created": True}), \
             patch.object(bp, "_compose_snapshot", return_value=None), \
             patch.object(bp, "_compose_healthy", return_value=False), \
             patch.object(frank.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "API identity changed"):
                frank.ensure_riley_activity(bp, roots)
            run.assert_not_called()

    def test_checkout_refuses_dirty_and_divergent_worktrees(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            remote, source = base / "remote", base / "mobile"
            remote.mkdir()
            def git(cwd, *args):
                return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
            git(remote, "init", "-b", "release/2.0")
            (remote / "file").write_text("first")
            git(remote, "add", "file")
            git(remote, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "initial")
            git(base, "clone", "-b", "release/2.0", str(remote), str(source))
            roots = {"mobile": source}
            root, head = frank.prepare_checkout(roots)
            self.assertEqual(frank.git(root, "rev-parse", "HEAD"), head)
            (root / "file").write_text("user change")
            with self.assertRaisesRegex(ValueError, "changes"):
                frank.prepare_checkout(roots)
            self.assertEqual((root / "file").read_text(), "user change")
            self.assertEqual(frank.git(source, "rev-parse", "HEAD"), head)

    def test_shared_shutdown_preserves_frank_and_auth_borrowers(self):
        for borrower in ("franksim", "auth"):
            with patch.object(bp, "_read_lease", side_effect=lambda n: {"created": True, "identity": {}}
                              if n in ("shared", borrower) else None), \
                 patch.object(bp, "_identity", return_value={}), \
                 patch.object(bp, "_component_lock", return_value=contextlib.nullcontext()), \
                 contextlib.redirect_stderr(io.StringIO()):
                # Exercise the same guard after admission, before container inspection.
                self.assertEqual(bp._service_down_owned_locked("shared", {"server": Path("/")}), 3)

    def test_repeated_stop_without_lease_is_safe(self):
        with patch.object(bp, "_read_lease", return_value=None), \
             patch.object(bp, "_component_lock", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_stop_wrapper_owned_group") as stop:
            self.assertEqual(bp._service_down_owned("franksim", {"server": Path("/")}), 0)
            self.assertEqual(bp._service_down_owned("franksim", {"server": Path("/")}), 0)
            stop.assert_not_called()

    def test_stop_waits_for_asynchronous_device_shutdown(self):
        states = [{"devices": {"runtime": [{"udid": "A", "state": "Booted"}]}},
                  {"devices": {"runtime": [{"udid": "A", "state": "Shutdown"}]}}]
        with patch.object(frank, "inventory", side_effect=states), \
                patch.object(frank.time, "sleep"), \
                patch.object(bp, "_paired_ios_status", return_value=[]):
            frank.wait_for_shutdown(bp, "A")

    def test_stop_preserves_device_with_unverifiable_state(self):
        with patch.object(frank, "inventory", return_value={"devices": {}}), \
                patch.object(bp, "_paired_ios_status", return_value=[]):
            with self.assertRaisesRegex(ValueError, "cannot be verified"):
                frank.wait_for_shutdown(bp, "A")

    def test_stop_during_preparation_preserves_launch(self):
        with patch.object(bp, "_open_component_guard", return_value=None), \
             patch.object(bp, "_service_down_owned") as stop:
            with self.assertRaisesRegex(ValueError, "preparing"):
                frank.main(bp, ["stop"], {})
            stop.assert_not_called()

    def test_shutdown_guard_serializes_admission(self):
        import fcntl
        with tempfile.TemporaryDirectory() as temp, patch.object(bp, "IOS_OWNERS", Path(temp) / "owners"):
            entered, finished = threading.Event(), threading.Event()
            def admit():
                with (bp.IOS_OWNERS / "admission.lock").open("a") as lock:
                    entered.set()
                    fcntl.flock(lock, fcntl.LOCK_EX)
                    finished.set()
            with bp._paired_ios_guard(include_legacy=True):
                thread = threading.Thread(target=admit)
                thread.start()
                self.assertTrue(entered.wait(2))
                self.assertFalse(finished.wait(.05))
            thread.join(2)
            self.assertTrue(finished.is_set())


if __name__ == "__main__":
    unittest.main()
