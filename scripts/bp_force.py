"""Explicitly confirmed shutdown of this hub's verified shared containers."""
import contextlib
import errno
import fcntl
import hashlib
import json
import os
import re
import socket
import subprocess
import sys


def _metadata_dirs(bp):
    """Enumerate hub metadata without silently skipping unreadable worktrees."""
    common = bp.COMMON_GIT_DIR
    dirs = [common]
    worktrees = common / "worktrees"
    if worktrees.is_symlink():
        raise ValueError("Unsafe hub worktree metadata")
    try:
        entries = list(worktrees.iterdir())
    except FileNotFoundError:
        entries = []
    for entry in entries:
        if entry.is_symlink() or not entry.is_dir():
            raise ValueError("Unresolved hub worktree metadata")
        dirs.append(entry)
    if bp.GIT_DIR not in dirs:
        raise ValueError("Current hub metadata could not be verified")
    return dirs


def _listener_absent(port):
    """Only a refused connection establishes that the local port is unused."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            return sock.connect_ex(("127.0.0.1", port)) == errno.ECONNREFUSED
    except OSError:
        return False


def _simulators_absent():
    """Treat unavailable or unreadable CoreSimulator inventory as unresolved."""
    try:
        result = subprocess.run(["xcrun", "simctl", "list", "devices", "booted", "--json"],
                                capture_output=True, text=True, timeout=5, check=False)
        if result.returncode:
            return False
        devices = json.loads(result.stdout)["devices"]
        return (isinstance(devices, dict) and
                all(isinstance(rows, list) and not rows for rows in devices.values()))
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        return False


def _require_no_dependencies(bp):
    for directory in _metadata_dirs(bp):
        runs = directory / "bp-runs"
        if runs.is_symlink():
            raise ValueError("Hub lease directory is unsafe")
        try:
            names = {entry.name for entry in runs.iterdir()}
        except FileNotFoundError:
            names = set()
        for component in ("auth", "mobile", "admin", "franksim"):
            if f"{component}.json" in names:
                raise ValueError(f"An active or unresolved {component} lease exists")
        if directory != bp.GIT_DIR and "shared.json" in names:
            raise ValueError("Another hub has a shared ownership record")

    owners = bp.IOS_OWNERS
    if owners.is_symlink():
        raise ValueError("Simulator ownership directory is unsafe")
    try:
        stat = owners.lstat()
    except FileNotFoundError:
        stat = None
    if stat:
        if stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise ValueError("Simulator ownership directory is unsafe")
        for entry in owners.iterdir():
            if entry.is_symlink() or entry.is_dir() or entry.name.startswith("shared-borrow-"):
                raise ValueError("An active or unresolved simulator or shared reservation exists")
    if bp._paired_ios_status():
        raise ValueError("An active or unresolved simulator lease exists")
    if not _simulators_absent():
        raise ValueError("Simulator inventory is active or could not be verified")
    for port in (9099, 4000, 3001, 4100, 8081, 8082):
        if not _listener_absent(port):
            raise ValueError(f"Local port {port} is occupied or could not be inspected")


def plan(bp, roots):
    root = roots["server"]
    if not bp._status_server_valid(root):
        raise ValueError("Server checkout identity is unverified")
    lease = bp._read_lease("shared")
    if (not lease or not lease.get("created") or not isinstance(lease.get("run_id"), str) or not lease["run_id"] or
        lease.get("_invalid") or lease.get("state") == "stopping"):
        raise ValueError("This hub has no eligible shared ownership record")
    identity = lease.get("identity") or {}
    current = bp._identity(root, "shared", "normal")
    keys = ("root", "revision", "device", "inode")
    runtime = bp._shared_runtime(root)
    if (not current or not isinstance(identity, dict) or
        any(current.get(k) is None or current.get(k) != identity.get(k) for k in keys) or
        identity.get("compose_project") not in (runtime["project"], f"beerpassport-frank-{os.getuid()}")):
        raise ValueError("Shared checkout identity changed or cannot be verified")
    recorded = identity.get("containers")
    if (not isinstance(recorded, list) or not recorded or
        any(not isinstance(cid, str) or not re.fullmatch(r"[0-9a-f]{64}", cid) for cid in recorded)
        or len(set(recorded)) != len(recorded)):
        raise ValueError("Recorded container IDs are invalid")
    snapshot = bp._owned_compose_snapshot(root, identity)
    if (not snapshot or len(snapshot) != len(recorded) or
        any(not isinstance(r, dict) or r.get("config_identity") != "current" or
            not isinstance(r.get("id"), str) or not re.fullmatch(r"[0-9a-f]{64}", r["id"]) or
            not isinstance(r.get("running"), bool) for r in snapshot) or
        {r.get("service") for r in snapshot} != {"postgres", "api"} or
        sorted(r["id"] for r in snapshot) != sorted(recorded)):
        raise ValueError("Exact owned container set could not be verified")
    _require_no_dependencies(bp)
    ids = sorted(r["id"] for r in snapshot)
    running = sorted(r["id"] for r in snapshot if r["running"])
    if not running:
        raise ValueError("No owned shared containers are running")
    if __package__:
        from scripts import bp_dashboard as dashboard
    else:
        import bp_dashboard as dashboard
    borrowers = []
    borrower_evidence = []
    for directory, hub in dashboard._hub_dirs(bp):
        path = directory / "bp-runs" / "shared.json"
        if directory != bp.GIT_DIR and path.exists():
            other = dashboard._read_record(path)
            ident = (other or {}).get("identity") or {}
            other_ids = ident.get("containers") if isinstance(ident, dict) else None
            if not isinstance(other_ids, list) or any(i in ids for i in other_ids):
                raise ValueError("Another hub has an ambiguous or overlapping shared lease")
        for component in ("auth", "mobile", "admin", "franksim"):
            path = directory / "bp-runs" / f"{component}.json"
            if path.exists():
                record = dashboard._read_record(path) or {}
                borrowers.append(f"{component} ({hub.name}, {record.get('state', 'unverified')})")
                borrower_evidence.append((str(hub), component, record.get("run_id"), record.get("manager_pid")))
    devices = bp._paired_ios_status()
    device_evidence = sorted((str(d.get("owner", "unknown")), str(d.get("device", "")),
                              str(d.get("state", "unknown")), str(d.get("checkout", ""))) for d in devices)
    reservations = []
    owners = bp.IOS_OWNERS
    if owners.exists():
        stat = owners.lstat()
        if owners.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise ValueError("Simulator ownership directory is unsafe")
        for path in sorted(owners.glob("shared-borrow-*.json")):
            record = dashboard._read_record(path) or {}
            reservations.append((path.name, record.get("purpose", "unknown"), record.get("pid")))
    evidence = dict(root=str(root.resolve()), run_id=lease.get("run_id"), identity=identity,
                    running=running, ids=ids, borrowers=sorted(borrowers),
                    borrower_evidence=sorted(borrower_evidence, key=lambda row: (row[0], row[1])),
                    devices=device_evidence, reservations=reservations)
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16]
    return dict(id=digest, project=identity["compose_project"], ids=ids, running=running,
                borrowers=sorted(borrowers), devices=device_evidence, reservations=len(reservations))


def describe(p):
    lines = ["Force shutdown plan · shared", f"Plan: {p['id']}", f"Project: {p['project']}",
             "Containers to stop:"] + [f"  {cid}" for cid in p["running"]]
    lines += ["Recorded possible borrowers:"] + ["  " + b for b in p["borrowers"]]
    if not p["borrowers"]:
        lines.append("  None recorded")
    lines += [f"Device leases: {len(p['devices'])} · shared reservations: {p['reservations']}",
              *[f"  {owner} · {state} · {device}" for owner, device, state, _ in p["devices"]],
              "Impact: clients using this stack may lose API/database access.",
              "Database volumes and other services will be preserved.",
              f"Execute: ./bp down --force shared --execute {p['id']}",
              "Execution requires typing the plan ID in an interactive terminal."]
    return "\n".join(lines)


@contextlib.contextmanager
def admission(bp):
    """Hold the same admission lock as shared borrower registration."""
    directory = bp.IOS_OWNERS
    directory.mkdir(mode=0o700, exist_ok=True)
    stat = directory.lstat()
    if directory.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise ValueError("Simulator ownership directory is unsafe")
    with (directory / "admission.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def main(bp, roots, args):
    if args != ["--plan"] and not (len(args) == 2 and args[0] == "--execute"):
        print("Usage: ./bp down --force shared --plan | --execute <plan-id>", file=sys.stderr)
        return 2
    try:
        proposed = plan(bp, roots)
        if args == ["--plan"]:
            print(describe(proposed))
            return 0
        if args[1] != proposed["id"]:
            raise ValueError("Plan changed. Generate a new plan")
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            raise ValueError("Force shutdown requires interactive user confirmation")
        print(describe(proposed))
        if input(f"Type STOP {proposed['id']} to confirm: ").strip() != f"STOP {proposed['id']}":
            raise ValueError("Confirmation declined")
        with admission(bp), bp._component_lock("shared"):
            checked = plan(bp, roots)
            if checked["id"] != proposed["id"]:
                raise ValueError("Plan changed during confirmation. Generate a new plan")
            lease = bp._read_lease("shared")
            identity = lease["identity"]
            bp._write_lease("shared", {**lease, "state": "stopping"})
            result = bp._stop_compose_ids(roots["server"], checked["running"])
            if result:
                raise ValueError("Container stop failed; ownership record preserved for inspection")
            stopped = bp._owned_compose_snapshot(roots["server"], identity)
            current = bp._read_lease("shared")
            if (stopped is None or any(r["running"] for r in stopped) or not current or
                current.get("run_id") != lease.get("run_id") or current.get("state") != "stopping"):
                raise ValueError("Stopped containers could not be reverified; preserving record")
            bp._write_lease("shared", {**current, "state": "stopped"})
        print("Verified shared containers stopped. Volumes preserved.")
        return 0
    except (ValueError, OSError, RuntimeError, EOFError) as error:
        print(f"bp: force shutdown: {error}", file=sys.stderr)
        return 3
