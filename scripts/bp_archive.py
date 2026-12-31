"""Archive a local lease only after its associated resources are absent."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


def plan(bp, roots, component):
    path = bp._lease_path(component)
    if path.is_symlink() or not path.is_file():
        raise ValueError("No safe local record to archive")
    raw = path.read_bytes()
    record = json.loads(raw)
    if not isinstance(record, dict) or not isinstance(record.get("identity"), dict):
        raise ValueError("Unreadable record; preserve it for inspection")
    pid = record.get("manager_pid")
    if component != "shared":
        if type(pid) is not int or pid <= 0:
            raise ValueError("Controller PID is missing; absence cannot be verified")
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            pass
        except OSError:
            raise ValueError("Controller identity is uncertain") from None
        else:
            raise ValueError("Controller PID still exists; inspect for an orphaned process")
        socket_path = record.get("socket")
        if socket_path and Path(socket_path).exists():
            raise ValueError("Controller socket remains; inspect it first")
    ports = {"shared": (54329, 3000), "auth": (9099, 4400, 4000),
             "mobile": (8081, 8082), "franksim": (8081, 8082), "admin": (3001, 4100)}[component]
    from importlib import import_module
    force = import_module(".bp_force", __package__) if __package__ else import_module("bp_force")
    if any(not force._listener_absent(port) for port in ports):
        raise ValueError("Associated listeners remain or could not be inspected")
    if component in ("mobile", "franksim", "auth") and not force._simulators_absent():
        raise ValueError("Simulator inventory is active or unavailable")
    if bp._paired_ios_status():
        raise ValueError("Simulator ownership records remain")
    if component == "shared":
        root = roots["server"]
        if not bp._status_server_valid(root):
            raise ValueError("Server checkout is unverified")
        runtime = bp._shared_runtime(root)
        projects = (runtime["project"], f"beerpassport-frank-{os.getuid()}")
        for project in projects:
            snapshot = bp._compose_snapshot(root, runtime["compose"], project, allow_legacy_postgres=True)
            if snapshot != []:
                raise ValueError("Associated containers remain or Docker inspection failed")
    evidence = dict(component=component, path=str(path), record_hash=hashlib.sha256(raw).hexdigest())
    return dict(evidence, id=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16])


def apply(bp, roots, component, plan_id):
    proposed = plan(bp, roots, component)
    if proposed["id"] != plan_id:
        raise ValueError("Archive plan changed")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Archival requires interactive approval")
    if input(f"Type ARCHIVE {plan_id} to approve: ").strip() != f"ARCHIVE {plan_id}":
        raise ValueError("Approval declined")
    with bp._paired_ios_guard(include_legacy=True), bp._component_lock(component):
        if plan(bp, roots, component) != proposed:
            raise ValueError("Archive plan changed")
        destination = bp.GIT_DIR / "bp-archives"
        destination.mkdir(mode=0o700, exist_ok=True)
        stat = destination.lstat()
        if destination.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise ValueError("Archive directory is unsafe")
        folder = Path(tempfile.mkdtemp(prefix=component + "-", dir=destination))
        target = folder / "record.json"
        os.rename(bp._lease_path(component), target)
        print("Record archived securely: " + str(target))
    return 0
