"""Conservative local Auth recovery. Never adopt or stop an unverified process."""
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request


def _run(args, **kwargs):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=5, check=False, **kwargs)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def process(pid):
    if type(pid) is not int or pid <= 0:
        return None
    parent = _run(["ps", "-p", str(pid), "-o", "ppid="])
    start = _run(["ps", "-p", str(pid), "-o", "lstart="])
    command = _run(["ps", "-p", str(pid), "-o", "comm="])
    if not parent or not parent.isdigit() or not start or not command:
        return None
    return dict(pid=pid, parent=int(parent), started=start, command=command)


def listener(port):
    raw = _run(["lsof", "-nP", "-a", "-iTCP:" + str(port), "-sTCP:LISTEN", "-t"])
    if not raw:
        return None
    ids = set(raw.splitlines())
    return process(int(next(iter(ids)))) if len(ids) == 1 and next(iter(ids)).isdigit() else None


def descendant(child, parent):
    seen = set()
    while child and child["pid"] not in seen and len(seen) < 32:
        if child["pid"] == parent:
            return True
        seen.add(child["pid"])
        child = process(child["parent"])
    return False


def _directory_hash(directory):
    digest = hashlib.sha256()
    for file in sorted(directory.rglob("*")):
        if file.is_symlink():
            raise ValueError("Unsafe export file")
        if file.is_file():
            digest.update(str(file.relative_to(directory)).encode() + b"\0")
            with file.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
    return digest.hexdigest()


def saved_export(root):
    directory = root / ".firebase/auth-emulator-data"
    metadata = directory / "firebase-export-metadata.json"
    try:
        if ((root / ".firebase").is_symlink() or directory.is_symlink() or
            metadata.is_symlink() or not metadata.is_file()):
            return dict(path=str(directory), state="missing or unsafe")
        return dict(path=str(directory), state="present", content_hash=_directory_hash(directory))
    except (OSError, ValueError):
        return dict(path=str(directory), state="unreadable")


def evidence(bp, roots):
    leases = []
    borrowers = []
    for directory in bp_force_dirs(bp):
        for component in ("auth", "mobile", "admin", "franksim"):
            path = directory / "bp-runs" / (component + ".json")
            if path.is_symlink():
                raise ValueError("Unsafe session record")
            if path.exists():
                try:
                    record = json.loads(path.read_text())
                    if not isinstance(record, dict):
                        raise ValueError()
                except (OSError, ValueError):
                    raise ValueError("Unreadable session record") from None
                hub = (directory.parent if directory == bp.COMMON_GIT_DIR else
                       Path((directory / "gitdir").read_text().strip()).parent)
                item = dict(component=component, hub=str(hub), run_id=record.get("run_id"),
                            manager_pid=record.get("manager_pid"), state=record.get("state"),
                            root=record.get("identity", {}).get("root") if isinstance(record.get("identity"), dict) else None,
                            record_hash=hashlib.sha256(path.read_bytes()).hexdigest())
                if component == "auth":
                    leases.append((directory, record, item))
                else:
                    borrowers.append(item)
    for device in bp._paired_ios_status():
        borrowers.append(dict(component="iOS", state=device.get("state", "unknown"),
                              owner=device.get("owner", "unknown"), device=device.get("device")))
    owners = bp.IOS_OWNERS
    if owners.is_symlink():
        raise ValueError("Unsafe simulator ownership directory")
    if owners.exists():
        st = owners.stat()
        if st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise ValueError("Unsafe simulator ownership directory")
        for path in owners.glob("shared-borrow-*.json"):
            borrowers.append(dict(component="shared reservation", record=path.name))
    endpoint = listener(9099)
    hub = listener(4400)
    controller = leases[0][2] if len(leases) == 1 else None
    manager = process(controller["manager_pid"]) if controller else None
    export = saved_export(roots["mobile"])
    working = recovery_import(bp)
    recovery = None
    if working:
        pointer = bp.COMMON_GIT_DIR / "bp-auth-recovery.json"
        recovery = dict(path=str(working), pointer_hash=hashlib.sha256(pointer.read_bytes()).hexdigest(),
                        export_hash=_directory_hash(working))
    blockers = []
    if len(leases) != 1 or leases[0][0] != bp.GIT_DIR:
        blockers.append("Exactly one controller in this hub is required")
    if not manager or not endpoint or not hub or not controller or not (
            descendant(endpoint, manager["pid"]) and descendant(hub, manager["pid"])):
        blockers.append("Auth and Firebase hub listeners must belong to the recorded live controller")
    if controller and controller["root"] != str(roots["mobile"].resolve()):
        blockers.append("Controller checkout differs from the configured mobile checkout")
    if leases:
        record = leases[0][1]
        if not bp_dashboard_manager(bp, leases[0][0], record) or record.get("state") == "stopping":
            blockers.append("Controller guard is not verified")
    if borrowers:
        blockers.append("Active or unresolved borrowers exist")
    # A running simulator without a lease may still use Auth.
    from importlib import import_module
    force = import_module(".bp_force", __package__) if __package__ else import_module("bp_force")
    if any(not force._listener_absent(port) for port in (3001, 4100, 8081, 8082)):
        blockers.append("A potential borrower listener is active or unavailable")
    if not force._simulators_absent():
        blockers.append("Simulator inventory is active or unavailable")
    if not bp.auth_ready():
        blockers.append("Auth configuration endpoint is not verified")
    evidence_data = dict(endpoint="http://127.0.0.1:9099", responding=bp.auth_ready(),
                         process=endpoint, hub_process=hub, controller=controller, manager=manager,
                         saved_export=export, recovery_export=recovery, borrowers=borrowers, blockers=blockers)
    digest = hashlib.sha256(json.dumps(evidence_data, sort_keys=True).encode()).hexdigest()[:16]
    return dict(evidence_data, id=digest)


def bp_force_dirs(bp):
    from importlib import import_module
    force = import_module(".bp_force", __package__) if __package__ else import_module("bp_force")
    return force._metadata_dirs(bp)


def bp_dashboard_manager(bp, directory, record):
    from importlib import import_module
    dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
    return dashboard._manager_matches(directory, "auth", record, bp)


def describe(p):
    lines = ["Auth recovery plan", "Plan: " + p["id"],
             "Endpoint: " + p["endpoint"] + (" responding" if p["responding"] else " unverified"),
             "Process: " + str(p["process"]), "Recorded controller: " + str(p["controller"]),
             "Saved export: " + str(p["saved_export"]), "Recovery export: " + str(p.get("recovery_export")),
             "Possible borrowers: " + str(p["borrowers"]),
             "Back up live Auth to a private hub Git metadata directory before stopping.",
             "Restart only the verified controller using the new export. Verify endpoint and controller.",
             "Impact: Auth requests briefly fail during restart. Existing data remains in the backup."]
    lines.append("Keep an immutable backup and a separate working export for future launches.")
    lines += ["Blocked: " + b for b in p["blockers"]]
    if not p["blockers"]:
        lines.append("Apply with ./bp fix repair auth --apply " + p["id"])
    return "\n".join(lines)


def _export_live(target):
    # The Firebase hub uses this endpoint for emulators:export. Avoid proxy
    # settings and write only beneath the newly created private directory.
    body = json.dumps(dict(path=str(target), initiatedBy="bp-recovery", targets=["auth"])).encode()
    request = urllib.request.Request("http://127.0.0.1:4400/_admin/export", data=body,
                                     headers={"Content-Type": "application/json"}, method="POST")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=60) as response:
        if response.status != 200:
            raise ValueError("Export failed")


def backup(bp, roots):
    directory = bp.COMMON_GIT_DIR / "bp-auth-backups"
    directory.mkdir(mode=0o700, exist_ok=True)
    st = directory.lstat()
    if directory.is_symlink() or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise ValueError("Backup directory is unsafe")
    target = Path(tempfile.mkdtemp(prefix="recovery-", dir=directory)) / "export"
    try:
        _export_live(target)
        meta = target / "firebase-export-metadata.json"
        if not meta.is_file() or meta.is_symlink():
            raise ValueError("Missing export metadata")
        data = json.loads(meta.read_text())
        auth = data.get("auth") or {}
        relative = auth.get("path")
        if not isinstance(relative, str) or not relative or not (target / relative).resolve().is_relative_to(target.resolve()):
            raise ValueError("Invalid export path")
        auth_dir = target / relative
        accounts = auth_dir / "accounts.json"
        config = auth_dir / "config.json"
        if (auth_dir.is_symlink() or accounts.is_symlink() or config.is_symlink() or
            not accounts.is_file() or not config.is_file()):
            raise ValueError("Incomplete export")
        for file in (accounts, config):
            if not isinstance(json.loads(file.read_text()), dict):
                raise ValueError("Invalid export")
        return target
    except (OSError, subprocess.SubprocessError, ValueError, TypeError) as error:
        raise ValueError("Protected live Auth backup could not be verified; service was preserved") from error


def recovery_import(bp):
    """Return the shared recovery working export, or None for the normal default."""
    pointer = bp.COMMON_GIT_DIR / "bp-auth-recovery.json"
    if pointer.is_symlink():
        raise ValueError("Unsafe Auth recovery pointer")
    if not pointer.exists():
        return None
    try:
        st = pointer.stat()
        if st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise ValueError()
        value = json.loads(pointer.read_text())
        path = Path(value["working"]).resolve()
        base = (bp.COMMON_GIT_DIR / "bp-auth-backups").resolve()
        if not path.is_relative_to(base) or not (path / "firebase-export-metadata.json").is_file():
            raise ValueError()
        return path
    except (OSError, KeyError, TypeError, ValueError):
        raise ValueError("Auth recovery pointer is invalid; preserve the backup") from None


def prepare_working_export(bp, backup_path):
    """Keep the original backup immutable and persist a separate working export."""
    working = backup_path.parent / "working"
    shutil.copytree(backup_path, working)
    return working


def publish_working_export(bp, working):
    pointer = bp.COMMON_GIT_DIR / "bp-auth-recovery.json"
    if pointer.is_symlink():
        raise ValueError("Unsafe Auth recovery pointer")
    fd, temporary = tempfile.mkstemp(prefix=".auth-recovery-", dir=bp.COMMON_GIT_DIR)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(dict(working=str(working)), stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, pointer)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)



def apply(bp, roots, plan_id):
    p = evidence(bp, roots)
    if p["id"] != plan_id or p["blockers"]:
        raise ValueError("Plan changed or recovery is blocked. Generate a new plan")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Auth recovery requires interactive approval")
    print(describe(p))
    if input("Type REPAIR " + plan_id + " to approve: ").strip() != "REPAIR " + plan_id:
        raise ValueError("Approval declined")
    with bp._paired_ios_guard(include_legacy=True):
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"]:
            raise ValueError("Plan changed after approval")
        target = backup(bp, roots)
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"]:
            raise ValueError("Plan changed during backup; backup preserved at " + str(target))
        working = prepare_working_export(bp, target)
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"]:
            raise ValueError("Plan changed while preparing recovery; backup preserved at " + str(target))
        publish_working_export(bp, working)
        # The admission guard is held. This helper rechecks the controller and identity.
        if bp._service_down_owned_locked("auth", roots):
            raise ValueError("Verified shutdown failed; backup preserved at " + str(target))
    # Start a new managed Auth process with the verified live export as its import.
    env = dict(os.environ, **{bp.ENV_KEYS[k]: str(v) for k, v in roots.items()})
    code = ("from scripts import bp_cli as b; import sys; "
            "sys.exit(b._service_up('auth', b.roots_from_env(), auth_import=sys.argv[1]))")
    try:
        subprocess.Popen([sys.executable, "-c", code, str(working)], cwd=bp.HUB, env=env,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if bp.auth_ready():
                record = bp._read_lease("auth") or {}
                if bp_dashboard_manager(bp, bp.GIT_DIR, record):
                    print("Auth restarted and endpoint verified. Backup: " + str(target))
                    return 0
            time.sleep(.25)
    except OSError:
        pass
    raise ValueError("Restart could not be verified. Preserve backup and inspect Auth: " + str(target))
