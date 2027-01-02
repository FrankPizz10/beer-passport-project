"""Archive a local lease only after its associated resources are absent."""
import hashlib
import json
import os
import errno
import socket
import stat
from pathlib import Path
import sys
import tempfile


def abandoned_socket(path):
    """Accept only a private BP socket with a refused connection."""
    try:
        node = Path(path)
        parent = node.parent
        st = node.lstat()
        directory = parent.lstat()
        if (node.is_symlink() or parent.is_symlink() or not stat.S_ISSOCK(st.st_mode)
                or st.st_uid != os.getuid() or directory.st_uid != os.getuid()
                or directory.st_mode & 0o077 or not parent.name.startswith("bp-sock-")
                or node.name != "control"):
            return False
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(.5)
            client.connect(str(node))
        return False
    except OSError as error:
        return error.errno == errno.ECONNREFUSED
    except (TypeError, ValueError):
        return False


def legacy_evidence(bp, roots, component, record, root, current, resources, force):
    """Reconstruct absence checks for the two historical launcher record formats."""
    identity = record["identity"]
    if component not in ("auth", "franksim"):
        raise ValueError("Legacy record lacks container or launcher resource evidence")
    if not resources.checkout_continuity(root, roots["mobile"], identity, current):
        raise ValueError("Git registration, recorded revision ancestry and checkout inode do not establish continuity")
    if not record.get("created") or not record.get("run_id"):
        raise ValueError("Legacy record lacks a creation or run identity")
    if component == "franksim":
        if identity.get("metro_port") != "8081" or not identity.get("simulator_udid"):
            raise ValueError("Legacy Frank record lacks a known Metro port or device")
        if not resources.device_shutdown(identity["simulator_udid"]):
            raise ValueError("The recorded simulator is booted, missing or unverified")
        ports = [8081]
        config_hash = None
    else:
        try:
            config = resources.configuration(root, component, identity)
        except (OSError, ValueError, KeyError, TypeError):
            raise ValueError("Current Auth configuration cannot establish the ports to inspect") from None
        ports, config_hash = config["ports"], config["config_hash"]
        # A recorded borrower must be reconciled first, even if its PID exited.
        for directory in force._metadata_dirs(bp):
            for name in ("mobile", "admin", "franksim"):
                if (directory / "bp-runs" / (name + ".json")).exists():
                    raise ValueError("A recorded " + name + " borrower must be reconciled first")
        if not all(force._listener_absent(p) and resources.ipv6_listener_absent(p)
                   for p in (3001, 4100, 8081, 8082)):
            raise ValueError("A possible Auth borrower listener remains or cannot be inspected")
    issues = []
    if not resources.legacy_processes_absent(root, issues):
        detail = "; ".join(issues) or "Process inventory unavailable"
        raise ValueError("Checkout has an unexplained process or its process inventory is unavailable. " +
                         detail + ". Preserve the process and ask its owner to finish or identify it")
    return dict(ports=ports, config_hash=config_hash)


def plan(bp, roots, component):
    path = bp._lease_path(component)
    if path.is_symlink() or not path.is_file():
        raise ValueError("No safe local record to archive")
    raw = path.read_bytes()
    record = json.loads(raw)
    if not isinstance(record, dict) or not isinstance(record.get("identity"), dict):
        raise ValueError("Unreadable record; preserve it for inspection")
    from importlib import import_module
    resources = import_module(".bp_resources", __package__) if __package__ else import_module("bp_resources")
    force = import_module(".bp_force", __package__) if __package__ else import_module("bp_force")
    identity = record["identity"]
    root = (bp.frank_checkout(roots) if component == "franksim" else
            roots["mobile"] if component == "auth" else
            roots["server"] if component == "shared" else roots[component])
    repo = "server" if component == "shared" else "admin" if component == "admin" else "mobile"
    if bp.validate_repo({repo: root}, repo):
        raise ValueError("Checkout repository identity is unverified")
    current = bp._identity(root, component, identity.get("mode", "normal"))
    # A Git commit can advance while the same checkout remains in place.
    # Archival also verifies the recorded configuration and resource evidence below.
    recorded = record.get("resource_evidence")
    # A changed device needs independent Git registration and history evidence.
    remount = (identity.get("device") != (current or {}).get("device") and
               resources.checkout_continuity(root, roots["mobile"] if component != "shared" else roots["server"],
                                             identity, current))
    keys = ("root", "inode") if remount else ("root", "device", "inode")
    changed = [k for k in keys if not current or current.get(k) is None or
               identity.get(k) is None or current.get(k) != identity.get(k)]
    if changed:
        raise ValueError("Checkout identity changed or cannot be verified: " + ", ".join(changed))
    if not current.get("revision"):
        raise ValueError("Checkout revision cannot be verified")
    legacy = not isinstance(recorded, dict)
    if legacy:
        recorded = legacy_evidence(bp, roots, component, record, root, current, resources, force)
    else:
        paths = recorded.get("config_paths") or []
        command = ["bash", paths[-1]] if component == "franksim" and paths else None
        try:
            configuration = resources.configuration(root, component, identity, command)
        except (ValueError, OSError, KeyError, TypeError):
            raise ValueError("Service configuration is unavailable") from None
        if any(recorded.get(k) != v for k, v in configuration.items()):
            raise ValueError("Recorded ports or service configuration changed")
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
        if not legacy and not resources.group_absent(recorded.get("child")):
            raise ValueError("Child process group is present or cannot be verified")
        if not socket_path or Path(socket_path).is_symlink():
            raise ValueError("Controller socket is unknown")
        if Path(socket_path).exists() and (legacy or not abandoned_socket(socket_path)):
            raise ValueError("Controller socket remains or is unknown")
    if any(not force._listener_absent(port) or not resources.ipv6_listener_absent(port)
           for port in recorded["ports"]):
        raise ValueError("Associated listeners remain or could not be inspected")
    devices = bp._paired_ios_status()
    udid = identity.get("simulator_udid")
    if component in ("mobile", "franksim") and udid:
        if not resources.device_shutdown(udid):
            raise ValueError("The recorded simulator is booted, missing or unverified")
        if any(not d.get("device") or d["device"].upper() == str(udid).upper()
               for d in devices):
            raise ValueError("The recorded simulator has an unresolved ownership record")
    else:
        if not legacy and component in ("mobile", "franksim", "auth") and not force._simulators_absent():
            raise ValueError("Simulator inventory is active or unavailable")
        if devices:
            raise ValueError("Simulator ownership records remain")
    if component == "shared" and not resources.container_resources_absent(identity):
        raise ValueError("Associated containers remain or Docker inspection failed")
    if not legacy and not resources.checkout_cwds_absent(root):
        raise ValueError("Checkout process inventory is active or unavailable")
    evidence = dict(component=component, path=str(path), record_hash=hashlib.sha256(raw).hexdigest(),
                    checkout=str(root), revision=current["revision"], ports=recorded["ports"],
                    device=current.get("device"), inode=current.get("inode"),
                    config_hash=recorded["config_hash"], legacy=legacy, remount=bool(remount),
                    limitations=("Legacy resource evidence was not recorded. Git registration, revision ancestry, "
                                 "controller exit, socket, checkout processes and relevant listeners are checked. "
                                 "Detached processes outside these observations cannot be identified."
                                 if legacy else "Process groups, checkout working directories, listeners and simulator "
                                 "inventory are checked. Detached processes outside these observations cannot be identified."))
    return dict(evidence, id=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16])


def apply(bp, roots, component, plan_id):
    proposed = plan(bp, roots, component)
    if proposed["id"] != plan_id:
        raise ValueError("Archive plan changed")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Archival requires interactive approval")
    if input(f"Type ARCHIVE {plan_id} to approve: ").strip() != f"ARCHIVE {plan_id}":
        raise ValueError("Approval declined")
    device = None
    if component in ("mobile", "franksim"):
        device = bp._read_lease(component)["identity"].get("simulator_udid") or None
    with bp._paired_ios_guard(include_legacy=True, device=device), bp._component_lock(component):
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
