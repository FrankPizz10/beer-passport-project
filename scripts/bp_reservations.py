"""Archive abandoned shared reservations after their session has been archived."""
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid

if __package__:
    from .bp_archive import abandoned_socket
    from .bp_resources import group_absent, device_shutdown, ipv6_listener_absent
    from .bp_force import _metadata_dirs, _listener_absent
else:
    from bp_archive import abandoned_socket
    from bp_resources import group_absent, device_shutdown, ipv6_listener_absent
    from bp_force import _metadata_dirs, _listener_absent


def plan(bp, name):
    if not re.fullmatch(r"shared-borrow-[0-9a-f]{32}\.json", name):
        raise ValueError("Invalid reservation name")
    directory = bp.IOS_OWNERS
    ds = directory.lstat()
    if directory.is_symlink() or ds.st_uid != os.getuid() or ds.st_mode & 0o077:
        raise ValueError("Unsafe reservation directory")
    path = directory / name
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise ValueError("Unsafe reservation")
    raw = path.read_bytes()
    record = json.loads(raw)
    pid = record.get("pid")
    if record.get("purpose") != "franksim" or type(pid) is not int or pid <= 0:
        raise ValueError("Unknown reservation identity")
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        pass
    except OSError:
        raise ValueError("Reservation controller is unverified") from None
    else:
        raise ValueError("Reservation controller PID exists")
    matches = []
    for metadata in _metadata_dirs(bp):
        for lease in (metadata / "bp-runs").glob("*.json"):
            if lease.is_symlink():
                raise ValueError("Unsafe session record")
            if json.loads(lease.read_text()).get("manager_pid") == pid:
                raise ValueError("Session record must be reconciled first")
        for archived in (metadata / "bp-archives").glob("franksim-*/record.json"):
            if archived.is_symlink():
                continue
            data = archived.read_bytes()
            session = json.loads(data)
            if session.get("manager_pid") == pid:
                matches.append((archived, data, session))
    if len(matches) != 1:
        raise ValueError("A unique archived Frank session is required")
    archived, data, session = matches[0]
    started = session.get("started")
    if (type(started) is not int or not 0 <= started - st.st_mtime <= 3600
            or archived.parent.stat().st_mtime < started):
        raise ValueError("Reservation timing does not match the archived session")
    resource = session.get("resource_evidence") or {}
    identity = session.get("identity") or {}
    if identity.get("shared_reservation") not in (None, name):
        raise ValueError("Reservation does not match archived session")
    child = resource.get("child")
    if not group_absent(child) or not identity.get("simulator_udid") or not device_shutdown(identity["simulator_udid"]):
        raise ValueError("Session resources are active or unverified")
    ports = resource.get("ports")
    if not isinstance(ports, list) or not ports or any(
            type(p) is not int or not _listener_absent(p) or not ipv6_listener_absent(p) for p in ports):
        raise ValueError("Session listeners are active or unverified")
    sock = session.get("socket")
    if not sock or Path(sock).is_symlink() or (Path(sock).exists() and not abandoned_socket(sock)):
        raise ValueError("Session control socket is unverified")
    evidence = dict(name=name, reservation_hash=hashlib.sha256(raw).hexdigest(),
                    session_hash=hashlib.sha256(data).hexdigest(), archive=str(archived))
    return dict(evidence, id=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16])


def apply(bp, name, plan_id):
    proposed = plan(bp, name)
    if proposed["id"] != plan_id:
        raise ValueError("Reservation plan changed")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Reservation archival requires a terminal")
    if input(f"Type ARCHIVE {plan_id} to approve: ").strip() != f"ARCHIVE {plan_id}":
        raise ValueError("Approval declined")
    with (bp.IOS_OWNERS / "admission.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if plan(bp, name) != proposed:
            raise ValueError("Reservation plan changed")
        target = bp.IOS_OWNERS / ("archived-" + name + "-" + uuid.uuid4().hex)
        os.rename(bp.IOS_OWNERS / name, target)
    print("Reservation archived: " + str(target))
    return 0
