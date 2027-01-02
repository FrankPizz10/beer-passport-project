"""Conservative local Auth recovery. Never adopt or stop an unverified process."""
import hashlib
import contextlib
import io
import fcntl
from types import SimpleNamespace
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


def pid_state(pid):
    if type(pid) is not int or pid <= 0:
        return "PID unknown"
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return "PID exited"
    except OSError:
        return "PID not verified"
    return "PID exists, identity unverified"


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
                            pid_state=pid_state(record.get("manager_pid")),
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
    ui = listener(4000)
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
    if not manager or not endpoint or not hub or not ui or not controller or not (
            descendant(endpoint, manager["pid"]) and descendant(hub, manager["pid"])
            and descendant(ui, manager["pid"])):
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
                         process=endpoint, hub_process=hub, ui_process=ui, controller=controller, manager=manager,
                         controller_guard_verified=bool(len(leases) == 1 and bp_dashboard_manager(bp, leases[0][0], leases[0][1]) and leases[0][1].get("state") != "stopping"),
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
    controller = p.get("controller")
    export = p["saved_export"]
    lines = ["Auth recovery plan", "Plan: " + p["id"],
             "Endpoint: " + p["endpoint"] + (" responding" if p["responding"] else " unverified"),
             "Listener: " + ("observed" if p.get("process") else "not verified"),
             ("Recorded controller: " + str(controller.get("hub")) + " · " +
              ("process observed" if p.get("manager") else "process not verified")) if controller
             else "Recorded controller: none or ambiguous",
             "Saved export: " + export.get("state", "unknown") + " · " + export.get("path", "unknown"),
             "Recovery export: " + ("preserved" if p.get("recovery_export") else "none recorded"),
             "Possible borrowers:"]
    lines += ["  " + str(b.get("component", "unknown")) + " · " +
              str(b.get("hub") or b.get("owner") or b.get("record") or "unverified") +
              " · " + ("recorded " if b.get("state") else "") + str(b.get("state", "unverified")) +
              (" · " + b["pid_state"] if b.get("pid_state") else "") for b in p["borrowers"]]
    if not p["borrowers"]:
        lines.append("  None recorded; unobserved clients may still exist.")
    if p["blockers"]:
        lines.append("Preserve the export and any live controllers. Resolve the blockers before restarting Auth.")
    else:
        lines += [
                 "If approved and verified, back up live Auth to a private hub Git metadata directory before stopping.",
                 "Restart only the verified controller using the new export. Verify endpoint and controller.",
                 "Impact: Auth requests briefly fail during restart. Existing data remains in the backup."]
    lines.append("Keep an immutable backup and a separate working export for future launches.")
    lines += ["Blocked: " + b for b in p["blockers"]]
    if not p["blockers"]:
        if p.get("owner_selected"):
            lines.append("Auth restart requires an updated CLI in the owning checkout. Owner selection supports planning only.")
        else:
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
    _write_private(pointer, dict(working=str(working)))


def _write_private(pointer, value):
    if pointer.is_symlink():
        raise ValueError("Unsafe Auth recovery state")
    fd, temporary = tempfile.mkstemp(prefix=".auth-recovery-", dir=pointer.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, pointer)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)



def pending_path(bp):
    return bp.COMMON_GIT_DIR / "bp-auth-pending.json"


def _pointer_hash(bp):
    path = bp.COMMON_GIT_DIR / "bp-auth-recovery.json"
    if path.is_symlink():
        raise ValueError("Unsafe Auth recovery pointer")
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def pending(bp):
    path = pending_path(bp)
    if path.is_symlink():
        raise ValueError("Unsafe pending Auth recovery")
    if not path.exists():
        return None
    try:
        st = path.stat()
        if st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise ValueError()
        p = json.loads(path.read_text())
        if (not isinstance(p, dict) or any(not isinstance(p.get(k), str) or not p[k]
                for k in ("working", "backup", "root", "hub", "original_run_id"))
                or "previous_pointer_hash" not in p):
            raise ValueError()
        replacement = p.get("replacement")
        base = (bp.COMMON_GIT_DIR / "bp-auth-backups").resolve()
        working = Path(p["working"]).resolve()
        backup = Path(p["backup"]).resolve()
        if replacement and (not isinstance(replacement, dict) or type(replacement.get("pid")) is not int
                            or not replacement.get("started") or not isinstance(replacement.get("status"), str)
                            or Path(replacement["status"]).resolve().parent != working.parent):
            raise ValueError()
        if not working.is_relative_to(base) or not backup.is_relative_to(base):
            raise ValueError()
        if not (working / "firebase-export-metadata.json").is_file() or not (
                backup / "firebase-export-metadata.json").is_file():
            raise ValueError()
        return p
    except (OSError, ValueError, KeyError, TypeError):
        raise ValueError("Pending Auth recovery is invalid; preserve all backups") from None


def _failure_category(output):
    # Only fixed messages leave the manager. Firebase output and exception text
    # may contain account data or credentials.
    for marker, category in (
        ("Auth runtime unavailable", "pinned Node runtime unavailable"),
        ("cannot start auth", "Firebase executable could not be started"),
        ("Auth startup: address in use", "a required port is occupied"),
        ("Auth startup: import failed", "Firebase could not import the working export"),
        ("Auth startup: config failed", "Firebase configuration was rejected"),
        ("Auth startup: dependency missing", "Firebase dependency is missing"),
        ("local service operation failed", "local service setup failed"),
    ):
        if marker in output:
            return category
    return "manager or Firebase exited before readiness; inspect runtime and Firebase configuration"


def manager_entry(status, working):
    """Run the existing lifecycle manager with bounded, sanitized exit evidence."""
    from importlib import import_module
    bp = import_module(".bp_cli", __package__) if __package__ else import_module("bp_cli")
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = bp._service_up("auth", bp.roots_from_env(), auth_import=working,
                                  auth_detached=True, auth_status=status)
    except Exception:
        code = 126
    _write_private(Path(status), dict(exit_code=code, reason=_failure_category(output.getvalue())))
    return code


def replacement_ready(bp, roots, manager, status):
    try:
        path = Path(status)
        if path.is_symlink():
            return False
        ready = json.loads(path.read_text())
        if ready.get("ready") is not True or ready.get("manager_pid") != manager.pid:
            return False
    except (OSError, ValueError, TypeError, AttributeError):
        return False
    if manager.poll() is not None:
        return False
    record = bp._read_lease("auth") or {}
    ident = record.get("identity") or {}
    if (record.get("manager_pid") != manager.pid or record.get("state") != "running" or
        ident.get("root") != str(roots["mobile"].resolve()) or
        not bp_dashboard_manager(bp, bp.GIT_DIR, record)):
        return False
    endpoint, hub, ui = listener(9099), listener(4400), listener(4000)
    return bool(endpoint and hub and ui and descendant(endpoint, manager.pid) and
                descendant(hub, manager.pid) and descendant(ui, manager.pid) and bp.auth_ready())


@contextlib.contextmanager
def recovery_lock(bp):
    path = bp.COMMON_GIT_DIR / "bp-auth-recovery.lock"
    fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another Auth recovery is in progress") from None
        yield
    finally:
        os.close(fd)


def finish_replacement(bp, state):
    current = _pointer_hash(bp)
    if current != state["previous_pointer_hash"] and recovery_import(bp) != Path(state["working"]).resolve():
        raise ValueError("Previous recovery state changed; pending recovery preserved")
    publish_working_export(bp, Path(state["working"]))
    pending_path(bp).unlink()
    print("Auth replacement verified. Backup: " + state["backup"])
    return 0


def launch_replacement(bp, roots, state):
    with recovery_lock(bp):
        current = pending(bp)
        if current != state:
            raise ValueError("Pending recovery changed; preserve the backup")
        prior = state.get("replacement")
        observed = process(prior["pid"]) if prior else None
        if observed and observed["started"] == prior["started"]:
            raise ValueError("Replacement manager still exists; inspect it before resuming")
        return _launch_replacement(bp, roots, state)


def _launch_replacement(bp, roots, state):
    working = Path(state["working"])
    status = working.parent / ("manager-status-" + os.urandom(8).hex() + ".json")
    env = dict(os.environ, **{bp.ENV_KEYS[k]: str(v) for k, v in roots.items()})
    code = "from scripts.bp_auth_recovery import manager_entry; import sys; sys.exit(manager_entry(*sys.argv[1:]))"
    try:
        manager = subprocess.Popen([sys.executable, "-c", code, str(status), str(working)],
                                   cwd=bp.HUB, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   start_new_session=True)
    except OSError:
        raise ValueError("Could not start the Auth manager; pending recovery and backup preserved") from None
    info = process(manager.pid)
    if info:
        state = dict(state, replacement=dict(pid=manager.pid, started=info["started"], status=str(status)))
        try:
            _write_private(pending_path(bp), state)
        except OSError:
            raise ValueError(f"Manager {manager.pid} started but recovery state could not be recorded; inspect it") from None
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        code = manager.poll()
        if code is not None:
            reason = "manager exited before readiness"
            try:
                result = json.loads(status.read_text())
                candidate = result.get("reason")
                allowed = ("pinned Node runtime unavailable", "Firebase executable could not be started",
                           "a required port is occupied", "Firebase could not import the working export",
                           "Firebase configuration was rejected", "Firebase dependency is missing",
                           "local service setup failed",
                           "manager or Firebase exited before readiness; inspect runtime and Firebase configuration")
                if candidate in allowed:
                    reason = candidate
            except (OSError, ValueError, AttributeError):
                pass
            raise ValueError(f"Auth manager exited ({code}): {reason}. Pending recovery and backup preserved")
        if replacement_ready(bp, roots, manager, status):
            # Publish only after the new manager and its listeners are verified.
            if not info:
                raise ValueError(f"Manager {manager.pid} identity is unavailable; preserve pending recovery")
            return finish_replacement(bp, state)
        time.sleep(.25)
    raise ValueError(f"Auth manager {manager.pid} did not become ready; preserve it and inspect pending recovery")


def apply(bp, roots, plan_id):
    p = evidence(bp, roots)
    if p["id"] != plan_id or p["blockers"] or pending(bp):
        raise ValueError("Plan changed or recovery is blocked. Generate a new plan")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Auth recovery requires interactive approval")
    print(describe(p))
    if input("Type REPAIR " + plan_id + " to approve: ").strip() != "REPAIR " + plan_id:
        raise ValueError("Approval declined")
    with bp._paired_ios_guard(include_legacy=True):
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"] or pending(bp):
            raise ValueError("Plan changed after approval")
        target = backup(bp, roots)
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"]:
            raise ValueError("Plan changed during backup; backup preserved at " + str(target))
        working = prepare_working_export(bp, target)
        checked = evidence(bp, roots)
        if checked["id"] != plan_id or checked["blockers"]:
            raise ValueError("Plan changed while preparing recovery; backup preserved at " + str(target))
        state = dict(working=str(working), backup=str(target), root=str(roots["mobile"].resolve()),
                     hub=str(bp.GIT_DIR), previous_pointer_hash=_pointer_hash(bp),
                     original_run_id=p["controller"]["run_id"])
        _write_private(pending_path(bp), state)
        if bp._service_down_owned_locked("auth", roots):
            raise ValueError("Verified shutdown failed; previous recovery state and backup preserved at " + str(target))
    return launch_replacement(bp, roots, state)


def resume_plan(bp, roots):
    state = pending(bp)
    if not state:
        raise ValueError("No pending Auth recovery")
    if state["hub"] != str(bp.GIT_DIR) or state["root"] != str(roots["mobile"].resolve()):
        raise ValueError("Use the hub and mobile checkout recorded for the pending recovery")
    pointer = _pointer_hash(bp)
    published = recovery_import(bp) == Path(state["working"]).resolve()
    if pointer != state["previous_pointer_hash"] and not published:
        raise ValueError("Previous recovery state changed; preserve the pending backup")
    replacement = state.get("replacement")
    action = "start"
    if replacement:
        observed = process(replacement["pid"])
        if observed and observed["started"] == replacement["started"]:
            manager = SimpleNamespace(pid=replacement["pid"], poll=lambda: None)
            if not replacement_ready(bp, roots, manager, replacement["status"]):
                raise ValueError("Replacement manager exists but is not verified; inspect it")
            action = "finalize"
    if not replacement and pointer == state["previous_pointer_hash"]:
        original = evidence(bp, roots)
        controller = original.get("controller") or {}
        if (not original["blockers"] and controller.get("run_id") == state["original_run_id"]
                and controller.get("state") == "running"):
            action = "cancel"
    if action in ("finalize", "cancel"):
        digest = hashlib.sha256(json.dumps(dict(state=state, action=action, pointer=pointer,
                                                controller=original["id"] if action == "cancel" else None,
                                                backup_hash=_directory_hash(Path(state["backup"])),
                                                working_hash=_directory_hash(Path(state["working"]))),
                                           sort_keys=True).encode()).hexdigest()[:16]
        return state, digest, action
    if published:
        raise ValueError("Published recovery has no verified manager; inspect it before starting")
    from importlib import import_module
    force = import_module(".bp_force", __package__) if __package__ else import_module("bp_force")
    for directory in force._metadata_dirs(bp):
        runs = directory / "bp-runs"
        if runs.is_symlink():
            raise ValueError("Unsafe session records")
        if runs.exists() and any((runs / (c + ".json")).exists() for c in ("auth", "mobile", "admin", "franksim")):
            raise ValueError("Active or unresolved sessions remain")
    if bp._paired_ios_status() or not force._simulators_absent() or any(
            not force._listener_absent(port) for port in (9099, 4400, 4000, 3001, 4100, 8081, 8082)):
        raise ValueError("Resources are active or could not be inspected")
    evidence = dict(state=state, working_hash=_directory_hash(Path(state["working"])),
                    backup_hash=_directory_hash(Path(state["backup"])))
    return state, hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16], action


def resume(bp, roots, plan_id=None):
    state, current, action = resume_plan(bp, roots)
    if plan_id is None:
        print("Pending Auth recovery: " + state["backup"])
        print("Finalize the verified replacement." if action == "finalize" else
              "Cancel pending recovery; the original controller is healthy. Backup will be retained." if action == "cancel" else
              "Start the verified working export. Impact: a new local Auth manager will start.")
        print("Apply with ./bp fix resume auth --apply " + current)
        return 0
    if current != plan_id or not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Resume plan changed or interactive approval is unavailable")
    if input("Type RESUME " + plan_id + " to approve: ").strip() != "RESUME " + plan_id:
        raise ValueError("Approval declined")
    with bp._paired_ios_guard(include_legacy=True):
        checked, current, checked_action = resume_plan(bp, roots)
        if checked != state or current != plan_id or checked_action != action:
            raise ValueError("Resume plan changed")
        if action in ("finalize", "cancel"):
            with recovery_lock(bp):
                if action == "cancel":
                    pending_path(bp).unlink()
                    print("Pending recovery cancelled. Backup: " + state["backup"])
                    return 0
                return finish_replacement(bp, state)
    return launch_replacement(bp, roots, state)
