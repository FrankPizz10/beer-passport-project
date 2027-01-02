"""Owner-facing release simulator workflow. All mutations stay within owned resources."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

MODELS = {"18": "iPhone 18", "18p": "iPhone 18 Pro",
          "18pm": "iPhone 18 Pro Max", "17e": "iPhone 17e"}


def parse(args):
    if not args:
        return "18pm", "test"
    if len(args) == 1 and args[0] in ("status", "stop"):
        return args[0], None
    if len(args) in (1, 2) and args[0] in MODELS and (len(args) == 1 or args[1] == "login"):
        return args[0], "login" if len(args) == 2 else "test"
    raise ValueError("Usage: bp franksim [18|18p|18pm|17e] [login] | status | stop")


def checkout(roots):
    return roots["mobile"].parent / "beer-passport-frank-release"


def run(args, cwd=None, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, text=True, **kwargs)


def git(root, *args):
    return run(["git", *args], cwd=root, capture_output=True).stdout.strip()


def prepare_checkout(roots):
    root, source = checkout(roots), roots["mobile"]
    run(["git", "fetch", "origin", "release/2.0"], cwd=source, timeout=90)
    head = git(source, "rev-parse", "FETCH_HEAD")
    if head != git(source, "rev-parse", "origin/release/2.0"):
        raise ValueError("Fetched release and origin/release/2.0 differ; preserve checkouts")
    if not root.exists():
        run(["git", "worktree", "add", "--detach", str(root), head], cwd=source)
        git_dir = Path(git(root, "rev-parse", "--absolute-git-dir"))
        with (git_dir / "bp-frank-release.json").open("x") as marker:
            json.dump({"checkout": str(root.resolve()), "source": str(source.resolve())}, marker)
    else:
        common = lambda p: (p / git(p, "rev-parse", "--git-common-dir")).resolve()
        if not (root / ".git").is_file() or common(root) != common(source):
            raise ValueError(f"{root} is not the dedicated mobile worktree")
        marker = Path(git(root, "rev-parse", "--absolute-git-dir")) / "bp-frank-release.json"
        try:
            owned = json.loads(marker.read_text())
        except (OSError, ValueError):
            owned = None
        if owned != {"checkout": str(root.resolve()), "source": str(source.resolve())}:
            raise ValueError("Frank checkout has no matching ownership marker; preserve it")
        if git(root, "branch", "--show-current"):
            raise ValueError("Frank checkout is attached to a branch; preserve it")
        if git(root, "status", "--porcelain", "--untracked-files=normal"):
            raise ValueError("Frank checkout has changes; preserve them and inspect manually")
        old = git(root, "rev-parse", "HEAD")
        if old != head:
            result = subprocess.run(["git", "merge-base", "--is-ancestor", old, head], cwd=root)
            if result.returncode != 0:
                raise ValueError("Frank checkout is not an ancestor of release; preserve it")
            run(["git", "switch", "--detach", head], cwd=root)
    for name in (".env", "GoogleService-Info.plist"):
        if not (root / name).exists() and (source / name).is_file():
            (root / name).symlink_to(source / name)
    # The mobile launcher also supports the shared Git common-dir .env config.
    return root, head


def inventory():
    return json.loads(run(["xcrun", "simctl", "list", "--json"], capture_output=True).stdout)


def wait_for_shutdown(bp, udid, timeout=30):
    """Wait for the launcher's asynchronous device shutdown; never signal it."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if any(row.get("device", "").upper() == udid.upper() for row in bp._paired_ios_status()):
            time.sleep(.2)
            continue
        devices = [device for group in inventory().get("devices", {}).values() for device in group
                   if device.get("udid", "").upper() == udid.upper()]
        if len(devices) != 1:
            raise ValueError("Frank's simulator state cannot be verified; preserve it")
        if devices[0].get("state") == "Shutdown":
            return
        time.sleep(.2)
    raise ValueError("Frank's simulator is still booting or shutting down; inspect it before retrying")


def select(data, model, leases, interactive=False, ask=input):
    name = MODELS[model]
    types = {t["identifier"]: t["name"] for t in data.get("devicetypes", [])}
    matching = []
    for runtime, devices in data.get("devices", {}).items():
        for device in devices:
            if not device.get("isAvailable", True):
                continue
            device_type = device.get("deviceTypeIdentifier")
            if (types.get(device_type) == name if device_type else device.get("name") == name):
                matching.append((runtime, device))
    occupied = {r.get("device", "").upper(): r for r in leases}
    free = [(runtime, d) for runtime, d in matching
            if d["udid"].upper() not in occupied and d.get("state") == "Shutdown"]
    if free:
        return sorted(free, key=lambda pair: pair[1]["udid"])[0][1]["udid"]
    conflicts = [f'{d["udid"]} ({occupied.get(d["udid"].upper(), {}).get("owner", "booted or unknown")})'
                 for _, d in matching]
    detail = ", ".join(conflicts) or "no matching device exists"
    print(f"bp: {name} unavailable for exclusive use: {detail}", file=sys.stderr)
    type_id = next((k for k, v in types.items() if v == name), None)
    compatible = [r for r in data.get("runtimes", [])
                  if r.get("isAvailable", True) and ".iOS-" in r.get("identifier", "")
                  and type_id in {t.get("identifier") for t in r.get("supportedDeviceTypes", [])}]
    if not type_id or not compatible:
        raise ValueError(f"Install a compatible {name} simulator runtime in Xcode, then retry")
    if not interactive:
        raise ValueError("Run bp franksim in an interactive terminal to approve creating a simulator")
    if ask(f"Create a new {name} simulator for Frank? [y/N] ").strip().lower() not in ("y", "yes"):
        raise ValueError("Simulator creation declined; existing devices preserved")
    runtime = sorted(compatible, key=lambda r: tuple(int(x) for x in r.get("version", "0").split(".")))[-1]
    return run(["xcrun", "simctl", "create", f"Frank {name}", type_id, runtime["identifier"]],
               capture_output=True).stdout.strip()


def auth_ready():
    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:9099/emulator/v1/projects/beerpassport-b31d8/config", timeout=2
        ) as response:
            if response.status != 200:
                return False
        with urllib.request.urlopen("http://127.0.0.1:4000/api/config", timeout=2) as response:
            config = json.load(response)
            auth = config.get("auth", {})
            return (config.get("projectId") == "beerpassport-b31d8"
                    and auth.get("port") == 9099 and auth.get("host") in ("127.0.0.1", "localhost"))
    except (OSError, ValueError, urllib.error.URLError):
        return False


def account_ready(bp, roots):
    # Inspect only the local fixture identity. Never read or print credentials.
    try:
        runtime = bp._shared_runtime(roots["server"])
        lease = bp._read_lease("shared") or {}
        project = lease.get("identity", {}).get("compose_project", runtime["project"])
        snapshot = bp._compose_snapshot(
            roots["server"], runtime["compose"], project, allow_legacy_postgres=True,
            postgres_port=runtime["postgres_port"], api_port=runtime["api_port"])
        if not bp._compose_healthy(snapshot) and not lease:
            peer = bp._peer_shared_snapshot(roots["server"])
            snapshot = peer[1] if peer else None
        if not bp._compose_healthy(snapshot):
            return False
        api = next(row["id"] for row in snapshot if row["service"] == "api")
        code = """
const { PrismaClient } = require('@prisma/client');
const { PrismaPg } = require('@prisma/adapter-pg');
const admin = require('firebase-admin');
const db = new URL(process.env.DATABASE_URL);
if (process.env.ENVIRONMENT !== 'DEV' || db.hostname !== 'postgres' ||
    db.pathname !== '/beerpassport_dev' || process.env.FIREBASE_PROJECT_ID !== 'beerpassport-b31d8' ||
    process.env.FIREBASE_AUTH_EMULATOR_HOST !== 'host.docker.internal:9099') process.exit(2);
const prisma = new PrismaClient({ adapter: new PrismaPg({ connectionString: db.toString() }) });
const app = admin.initializeApp({ projectId: 'beerpassport-b31d8' });
Promise.all([
  admin.auth(app).getUser('local-riley'),
  prisma.users.findUnique({ where: { uid: 'local-riley' }, select: { email: true, user_name: true } })
]).then(([auth, profile]) => {
  if (auth.email !== 'riley@beerpassport.test' || auth.disabled ||
      profile?.email !== auth.email || profile?.user_name !== 'local_riley') process.exitCode = 1;
}).catch(() => { process.exitCode = 1; }).finally(async () => {
  await prisma.$disconnect(); await app.delete();
});
"""
        return subprocess.run(["docker", "exec", api, "node", "-e", code],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=10).returncode == 0
    except (OSError, ValueError, StopIteration, subprocess.SubprocessError):
        return False


def ensure_riley_activity(bp, roots):
    """Add missing local Riley activity after verifying the account and API."""
    if not account_ready(bp, roots):
        raise ValueError("Riley fixture identity could not be verified; activity was preserved")
    runtime = bp._shared_runtime(roots["server"])
    lease = bp._read_lease("shared") or {}
    project = lease.get("identity", {}).get("compose_project", runtime["project"])
    snapshot = bp._compose_snapshot(roots["server"], runtime["compose"], project,
        allow_legacy_postgres=True, postgres_port=runtime["postgres_port"], api_port=runtime["api_port"])
    if not bp._compose_healthy(snapshot) and not lease:
        peer = bp._peer_shared_snapshot(roots["server"])
        snapshot = peer[1] if peer else None
    if not bp._compose_healthy(snapshot):
        raise ValueError("Local API identity changed before Riley activity could be checked")
    api = next(row["id"] for row in snapshot if row["service"] == "api")
    result = subprocess.run(["docker", "exec", api, "node", "scripts/riley-local-activity.cjs", "--apply"],
                            capture_output=True, text=True, timeout=30)
    if (result.returncode and isinstance(result.stderr, str)
            and "Cannot find module '" in result.stderr
            and "/scripts/riley-local-activity.cjs'" in result.stderr):
        # Older images predate the helper. Only stream the reviewed local-only version.
        helper = roots["server"] / "scripts/riley-local-activity.cjs"
        source = helper.read_bytes()
        if hashlib.sha256(source).hexdigest() != "cc74f6cba467abd7e39d690ba0b4e0b5dd584d6654db42f4e675af67b93d8e2b":
            raise ValueError("Riley helper changed. Update the local API image before launching.")
        result = subprocess.run(["docker", "exec", "-i", api, "node", "-", "--apply"],
            input=source + b"\nif (require.main !== module) main().catch(() => { process.exitCode = 1 })\n",
            capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError("Riley activity could not be restored. Check the local API fixture script.")
    print("bp: Riley's local activity is present; existing records were preserved")


def stopped_unleased_project(root, runtime, bp):
    """Read-only detection for choosing a different project, never adoption."""
    if any(bp._port_state(p) != "free" for p in (runtime["postgres_port"], runtime["api_port"])):
        return False
    try:
        result = run(["docker", "compose", "-p", runtime["project"], "-f", str(runtime["compose"]),
                      "ps", "--all", "--format", "json"], cwd=root, capture_output=True, timeout=5)
        output = result.stdout.strip()
        if not output:
            return False
        try:
            rows = json.loads(output)
            rows = rows if isinstance(rows, list) else [rows]
        except ValueError:
            rows = [json.loads(line) for line in output.splitlines()]
        return (bool(rows) and {r.get("Service") for r in rows} == {"api", "postgres"}
                and all(r.get("State") in ("exited", "created") for r in rows))
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def ensure_services(bp, roots, synthetic, reuse_only=False, approved_shared=None):
    isolated = None
    if not reuse_only and approved_shared is None and not bp._read_lease("shared"):
        runtime = bp._shared_runtime(roots["server"])
        if stopped_unleased_project(roots["server"], runtime, bp):
            isolated = f"beerpassport-frank-{os.getuid()}"
            print("bp: preserving stopped unleased Compose containers; using a separate local project and volume")
    if bp._service_up("shared", roots, shared_project=isolated, reuse_only=reuse_only, approved_shared=approved_shared):
        raise ValueError("Local API and PostgreSQL could not be verified or started")
    if not auth_ready():
        if bp._port_state(9099) != "free":
            raise ValueError("Auth Emulator identity is unverified; preserve it and ask its owner")
        bp.RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
        log_path = bp.RUNS / "auth-manager.log"
        fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as log:
            child = subprocess.Popen([sys.executable, str(bp.HUB / "bp"), "up", "auth"],
                                     env=dict(os.environ, BP_MOBILE_ROOT=str(roots["mobile"])),
                                     stdout=log, stderr=log, start_new_session=True)
        ready = False
        for _ in range(160):
            if auth_ready():
                ready = True
                break
            if child.poll() is not None:
                break
            time.sleep(.25)
        if not ready:
            raise ValueError(f"Auth Emulator did not become ready; inspect {log_path}")
    if synthetic:
        ensure_riley_activity(bp, roots)
    # Shared resources remain under their own leases and are never stopped by Frank.
    print("bp: local API and Auth Emulator ready; shared services remain independently managed")


def main(bp, args, roots, reuse_only=False, approved_shared=None):
    model, mode = parse(args)
    if model == "status":
        lease = bp._read_lease("franksim")
        from importlib import import_module
        dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
        directory = bp.GIT_DIR
        peer_hub = None
        if not lease:
            peers = [(d, h, dashboard._read_record(d / "bp-runs/franksim.json"))
                     for d, h in dashboard._hub_dirs(bp) if d != bp.GIT_DIR
                     and (d / "bp-runs/franksim.json").exists()]
            if len(peers) == 1:
                directory, peer_hub, lease = peers[0]
        public = {k: v for k, v in (lease or {}).items() if k in ("state", "run_id", "identity", "_invalid")}
        if lease and public.get("state") == "running":
            controller = ("exited" if dashboard._pid_exited(lease) else
                          "verified" if dashboard._manager_matches(directory, "franksim", lease, bp)
                          else "unverified")
            public["recorded_state"] = public["state"]
            public["state"] = controller
        report = {"component": "franksim", "lease": {
            k: v for k, v in public.items()
        }}
        if peer_hub:
            report["recorded_hub"] = str(peer_hub)
        print(json.dumps(report))
        for row in bp._paired_ios_status():
            if row.get("owner") == "frank" or row.get("state") == "unknown":
                print(json.dumps(row))
        return 0
    if model == "stop":
        guard = bp._open_component_guard("frank-prepare")
        if guard is None:
            raise ValueError("Frank launch is preparing; preserve it until admission completes")
        try:
            lease = bp._read_lease("franksim")
            result = bp._service_down_owned("franksim", roots)
            udid = (lease or {}).get("identity", {}).get("simulator_udid")
            if result == 0 and udid:
                wait_for_shutdown(bp, udid)
            return result
        finally:
            os.close(guard)
    if bp.validate_repo(roots, "mobile") or bp.validate_repo(roots, "server"):
        return 2
    guard = bp._open_component_guard("frank-prepare")
    if guard is None:
        raise ValueError("Another Frank launch is preparing; retry after it completes")
    def unlock():
        nonlocal guard
        if guard is not None:
            os.close(guard)
            guard = None
    try:
        lease = bp._read_lease("franksim")
        if lease:
            identity = lease.get("identity", {})
            root = checkout(roots)
            # Fetch without touching the active worktree.
            run(["git", "fetch", "origin", "release/2.0"], cwd=roots["mobile"])
            head = git(roots["mobile"], "rev-parse", "FETCH_HEAD")
            owner = bp._guard_owner("franksim")
            lock = bp._open_component_guard("franksim")
            if lock is not None:
                os.close(lock)
                raise ValueError("Frank lease is stale; preserve it for inspection")
            states = bp.bp_resources.simulator_states()
            if (owner and owner.get("run_id") == lease.get("run_id")
                    and owner.get("manager_pid") == lease.get("manager_pid")
                    and identity.get("root") == str(root) and identity.get("revision") == head
                    and identity.get("model") == model and identity.get("mode") == mode
                    and git(root, "rev-parse", "HEAD") == head
                    and not git(root, "status", "--porcelain", "--untracked-files=normal")
                    and states is not None
                    and states.get(str(identity.get("simulator_udid", "")).upper()) == "Booted"
                    and bp._port_state(8081) == "busy"
                    and any(r.get("owner") == "frank" and r.get("state") == "live"
                            and r.get("checkout") == str(root)
                            and r.get("device") == identity.get("simulator_udid")
                            for r in bp._paired_ios_status())):
                print("bp: compatible Frank session is already running")
                return 0
            raise ValueError("An incompatible Frank session is active; preserve it and use bp franksim stop first")
        # A direct mobile launcher may own Frank even without a hub lease.
        if any(r.get("owner") == "frank" or r.get("state") == "unknown" for r in bp._paired_ios_status()):
            raise ValueError("A Frank or unknown simulator lease exists; preserve it for inspection")
        root, head = prepare_checkout(roots)
        tools = root if (root / "scripts/ios-device-owner.py").is_file() else roots["mobile"]
        if not (tools / "scripts/ios-device-owner.py").is_file():
            raise ValueError("Mobile ownership tooling is missing; update the mobile PR checkout")
        directory, *_ = bp.runtime_bin(root)
        env = dict(os.environ, PATH=str(directory) + os.pathsep + os.environ.get("PATH", ""),
                   BEERPASSPORT_APP_ROOT=str(root), IOS_SIMULATOR_OWNER="frank",
                   IOS_SIMULATOR_TEST_ACCOUNT="riley")
        for key in ("BEERPASSPORT_METRO_SESSION_FILE", "BEERPASSPORT_IOS_DIR", "BEERPASSPORT_DERIVED_DATA"):
            env.pop(key, None)
        # Dependencies are installed only in the dedicated checkout.
        if not (root / "node_modules/.bin/expo").is_file():
            run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root, env=env)
        udid = select(inventory(), model, bp._paired_ios_status(), sys.stdin.isatty() and sys.stdout.isatty())
        env.update(IOS_SIMULATOR_UDID=udid, IOS_SIMULATOR_NAME=MODELS[model])
        with bp._shared_borrow_reservation() as reservation:
            ensure_services(bp, roots, mode == "test", reuse_only=reuse_only, approved_shared=approved_shared)
            command = ["bash", str(tools / "scripts/ios-simulator.sh"), mode]
            launch = {"root": root, "command": command, "env": env,
                      "identity": {"model": model, "simulator_udid": udid, "mode": mode,
                                   "account": "riley" if mode == "test" else "", "metro_port": "8081",
                                   "shared_reservation": reservation}}
            return bp._service_up("franksim", roots, mode, launch=launch, on_started=unlock)
    finally:
        unlock()
