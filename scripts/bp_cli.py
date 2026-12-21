"""Thin, repository-local BeerPassport command dispatcher."""
import os
import json
import hashlib
import time
import uuid
import signal
import socket
import tempfile
from pathlib import Path
import subprocess
import sys
if __package__:
    from scripts.startup import PROJECTS, is_expected_origin, probe
else:  # direct execution of scripts/test_bp_cli.py
    from startup import PROJECTS, is_expected_origin, probe

HUB = Path(__file__).resolve().parents[1]
DEFAULTS = {
    "hub": HUB,
    "mobile": HUB.parents[1] / "Frontend" / "beer-passport",
    "server": HUB.parents[1] / "Backend" / "beer-passport-server",
    "admin": HUB.parents[1] / "Admin" / "beer-passport-admin",
}
ENV_KEYS = {name: f"BP_{name.upper()}_ROOT" for name in DEFAULTS}
RUNS = HUB / ".git" / "bp-runs"


def _run_id():
    return f"{int(time.time())}-{uuid.uuid4().hex[:10]}"


def _lease_path(component):
    return RUNS / f"{component}.json"


def _identity(root, component, mode):
    """Stable local identity used to recheck ownership before shutdown."""
    try:
        stat = root.stat()
        revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                                  capture_output=True, text=True, check=False).stdout.strip()
        return {"component": component, "root": str(root.resolve()), "mode": mode,
                "revision": revision, "device": stat.st_dev, "inode": stat.st_ino}
    except OSError:
        return None


def _port_state(port):
    sock = socket.socket()
    sock.settimeout(.2)
    try:
        sock.connect(("127.0.0.1", port))
        return "busy"
    except OSError:
        return "free"
    finally:
        sock.close()


def _write_lease(component, value):
    RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = _lease_path(component)
    fd, temp = tempfile.mkstemp(prefix=".lease-", dir=RUNS)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _read_lease(component):
    try:
        return json.loads(_lease_path(component).read_text())
    except (OSError, ValueError):
        return None


def _process_start(pid):
    try:
        result = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)],
                                capture_output=True, text=True, timeout=2, check=False)
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def _service_up(component, roots, mode="normal"):
    # Preflight the complete service footprint before any write.
    if component == "shared":
        root, port = roots["server"], 54329
        compose = root / "docker-compose.local.yml"
        if not compose.is_file():
            print(f"bp: local server Compose file missing: {compose}", file=sys.stderr)
            return 2
        state = _port_state(port)
        lease = _read_lease(component)
        if state == "busy":
            if lease and lease.get("identity") == _identity(root, component, mode):
                print("bp: shared service already owned by this checkout; reusing it")
                return 0
            # Preserve any unowned listener without claiming shutdown rights.
            print("bp: shared service is already running; treating it as borrowed and preserving it")
            return 0
        project = "beerpassport-local-" + hashlib.sha256(str(root.resolve()).encode()).hexdigest()[:10]
        command = ["docker", "compose", "-p", project, "-f", str(compose), "up", "-d", "postgres", "api"]
    elif component == "mobile":
        root = roots["mobile"]
        port = None
        script = "ios:simulator:test" if mode == "synthetic" else "ios:simulator"
        command = ["npm", "run", "--silent", script]
    elif component == "admin":
        root = roots["admin"]
        port = None
        command = ["bash", "scripts/dev-local.sh"]
    else:
        return 2
    repo = "server" if component == "shared" else component
    if not root.is_dir():
        print(f"bp: {repo} checkout not found: {root} (set {ENV_KEYS[repo]})", file=sys.stderr)
        return 2
    state, origin = probe(root, "git", "--no-optional-locks", "remote", "get-url", "origin")
    expected = "FrankPizz10/" + PROJECTS[repo][1]
    if state != "ok" or not is_expected_origin(origin, expected):
        print(f"bp: cannot verify the configured {repo} checkout at {root}; preserving services", file=sys.stderr)
        return 2
    if component == "admin" and any(_port_state(p) != "busy" for p in (54329, 9099)):
        print("bp: admin requires PostgreSQL and Auth Emulator listeners; run 'bp doctor' for bounded checks", file=sys.stderr)
        return 3
    if component == "mobile" and mode == "synthetic":
        print("bp: synthetic authenticated mode is explicit; normal mobile mode remains the default")
    identity = _identity(root, component, mode)
    if identity is None:
        return 2
    lease = _read_lease(component)
    if lease:
        print(f"bp: {component} has an existing lease; inspect with 'bp status'", file=sys.stderr)
        return 3
    run_id = _run_id()
    if component == "shared":
        result = execute(command, root)
        if result:
            return result
        # A concurrent launcher may have won. Claim only if no lease appeared.
        if _read_lease(component):
            print("bp: another owner claimed shared during startup; leaving service untouched", file=sys.stderr)
            return 3
        identity["compose_project"] = project
        identity["port"] = port
        _write_lease(component, {"run_id": run_id, "identity": identity, "created": True})
        print(f"bp: shared startup requested (run {run_id}); use 'bp doctor' for bounded readiness checks")
        return 0
    print(f"bp: starting {component} with {command[0]} (run {run_id})")
    try:
        proc = subprocess.Popen(command, cwd=root, start_new_session=True)
    except OSError as error:
        print(f"bp: cannot start {component}: {error}", file=sys.stderr)
        return 126
    _write_lease(component, {"run_id": run_id, "identity": identity, "pid": proc.pid,
                              "process_start": _process_start(proc.pid),
                              "created": True, "started": int(time.time())})
    return proc.wait()


def _service_down_owned(component, roots):
    lease = _read_lease(component)
    if not lease or not lease.get("created"):
        print(f"bp: no owned {component} service recorded; nothing stopped")
        return 0
    identity = lease.get("identity", {})
    current = _identity(roots.get(component, roots["server"]), component, identity.get("mode", "normal"))
    if not current or any(current.get(k) != identity.get(k) for k in ("root", "revision", "device", "inode")):
        print(f"bp: {component} ownership identity changed; preserving service", file=sys.stderr)
        return 3
    if component == "shared":
        borrowers = [name for name in ("mobile", "admin") if _read_lease(name)]
        if borrowers:
            print(f"bp: shared service has recorded active borrowers ({', '.join(borrowers)}); preserving it", file=sys.stderr)
            return 3
        if _port_state(identity.get("port", 54329)) != "busy":
            _lease_path(component).unlink(missing_ok=True)
            return 0
        # Compose project identity is re-read before stop. Volumes are never removed.
        command = ["docker", "compose", "-p", identity["compose_project"], "-f",
                   str(Path(identity["root"]) / "docker-compose.local.yml"), "stop"]
        result = execute(command, Path(identity["root"]))
        if result:
            return result
    else:
        pid = lease.get("pid")
        if not pid:
            print(f"bp: {component} process identity is missing or changed; preserving it", file=sys.stderr)
            return 3
        started = _process_start(pid)
        if started is None:
            try:
                os.kill(pid, 0)
            except OSError:
                _lease_path(component).unlink(missing_ok=True)
                print(f"bp: removed stale {component} lease; recorded process is no longer running")
                return 0
            print(f"bp: {component} process identity is unavailable; preserving it", file=sys.stderr)
            return 3
        if started != lease.get("process_start"):
            print(f"bp: {component} process identity changed; preserving it", file=sys.stderr)
            return 3
        try:
            os.kill(pid, 0)
        except (OSError, TypeError):
            _lease_path(component).unlink(missing_ok=True)
            return 0
        # Verify process start via lease and only signal the recorded process group.
        try:
            os.killpg(pid, signal.SIGTERM)
        except OSError as error:
            print(f"bp: cannot stop owned {component}: {error}", file=sys.stderr)
            return 3
    _lease_path(component).unlink(missing_ok=True)
    return 0


def roots_from_env(env=None):
    env = os.environ if env is None else env
    return {name: Path(env.get(ENV_KEYS[name], path)).expanduser().resolve()
            for name, path in DEFAULTS.items()}


def execute(argv, cwd):
    try:
        return subprocess.run(argv, cwd=cwd, check=False).returncode
    except FileNotFoundError:
        print(f"bp: required command unavailable: {argv[0]}", file=sys.stderr)
        return 127
    except OSError as error:
        print(f"bp: cannot run {argv[0]} in {cwd}: {error}", file=sys.stderr)
        return 126


def run_repo(roots, repo, args):
    root = roots[repo]
    if not root.is_dir():
        print(f"bp: {repo} checkout not found: {root} (set {ENV_KEYS[repo]})", file=sys.stderr)
        return 2
    state, origin = probe(
        root, "git", "--no-optional-locks", "remote", "get-url", "origin"
    )
    if state != "ok":
        print(
            f"bp: cannot verify {repo} checkout at {root}: local Git origin is unavailable; "
            f"set {ENV_KEYS[repo]} to a Git checkout with origin configured",
            file=sys.stderr,
        )
        return 2
    expected = "FrankPizz10/" + PROJECTS[repo][1]
    if not is_expected_origin(origin, expected):
        print(
            f"bp: wrong repository at {root}: expected github.com/{expected}; "
            f"set {ENV_KEYS[repo]} to the intended checkout",
            file=sys.stderr,
        )
        return 2
    return execute(args, root)


def usage():
    print("Usage: bp status | doctor [mobile] | verify mobile [--resume] | up {shared|mobile|admin} [--synthetic-auth] | down --owned [shared|mobile|admin|all] | check {mobile|server|admin} | context A4", file=sys.stderr)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    roots = roots_from_env()
    if args == ["status"]:
        result = run_repo(roots, "hub", [sys.executable, str(HUB / "scripts/startup.py"), "hub", "--root", str(roots["hub"]), "--local"])
        for component in ("shared", "mobile", "admin"):
            lease = _read_lease(component)
            print(json.dumps({"component": component, "ownership": "owned" if lease else "unowned",
                              "run_id": lease.get("run_id") if lease else None}))
        return result
    if args == ["doctor"]:
        checks = {"shared-postgres": _port_state(54329), "auth-emulator": _port_state(9099),
                  "api": _port_state(3000), "admin-web": _port_state(3001)}
        for name, state in checks.items():
            print(json.dumps({"check": name, "result": state, "bounded": True}))
        return 0
    if args == ["doctor", "mobile"]:
        return run_repo(roots, "mobile", ["npm", "run", "--silent", "ios:doctor", "--", "--json"])
    if len(args) in (2, 3) and args[0] == "up" and args[1] in ("shared", "mobile", "admin"):
        if len(args) == 3 and not (args[1] == "mobile" and args[2] == "--synthetic-auth"):
            usage()
            return 2
        mode = "synthetic" if len(args) == 3 else "normal"
        return _service_up(args[1], roots, mode)
    if args[:2] == ["down", "--owned"]:
        selected = args[2] if len(args) == 3 else "all" if len(args) == 2 else None
        if selected not in ("shared", "mobile", "admin", "all"):
            usage()
            return 2
        components = ("admin", "mobile", "shared") if selected == "all" else (selected,)
        for component in components:
            code = _service_down_owned(component, roots)
            if code:
                return code
        return 0
    if len(args) >= 2 and args[:2] == ["verify", "mobile"]:
        extra = args[2:]
        if any(arg != "--resume" for arg in extra) or extra.count("--resume") > 1:
            usage()
            return 2
        return run_repo(roots, "mobile", ["npm", "run", "--silent", "ios:verify", "--", *extra])
    if len(args) == 2 and args[0] == "check" and args[1] in ("mobile", "server", "admin"):
        repo = args[1]
        checks = {
            "mobile": [["npm", "run", "lint"], ["npm", "run", "format:check"], ["npm", "run", "typecheck"], ["npm", "test"]],
            "server": [["npm", "run", "lint"], ["npm", "test"], ["npm", "run", "build"]],
            "admin": [["npm", "run", "lint"], ["npm", "run", "format:check"], ["npm", "test", "--", "--watchAll=false"], ["npm", "run", "build"]],
        }
        for command in checks[repo]:
            code = run_repo(roots, repo, command)
            if code:
                return code
        return 0
    if args == ["context", "A4"]:
        print(f"A4 approved API contracts brief: {roots['hub'] / 'issues/015-api-contracts.md'}")
        return 0 if (roots["hub"] / "issues/015-api-contracts.md").is_file() else 2
    usage()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
