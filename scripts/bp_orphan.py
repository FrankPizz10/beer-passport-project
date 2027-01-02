"""Guarded recovery for a Frank launcher whose controller exited."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

if __package__:
    from .bp_fix import module, owner_context
else:
    from bp_fix import module, owner_context


def plan(bp, roots, hub):
    with owner_context(bp, {"hub": hub}):
        record = bp._read_lease("franksim")
    if not record:
        raise ValueError("No Frank record")
    pid = record.get("manager_pid")
    if type(pid) is not int or pid <= 1:
        raise ValueError("Controller identity unavailable")
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        pass
    else:
        raise ValueError("Controller PID still exists")
    identity = record["identity"]
    root = bp.frank_checkout(roots)
    current = bp._identity(root, "franksim", identity.get("mode", "test"))
    resources = module("bp_resources")
    if not resources.checkout_continuity(root, roots["mobile"], identity, current):
        raise ValueError("Checkout continuity unavailable")
    child = (record.get("resource_evidence") or {}).get("child") or {}
    if not child.get("pid") or resources.child_identity(child["pid"]) != child:
        raise ValueError("Launcher identity changed")
    device = identity.get("simulator_udid")
    try:
        if str(uuid.UUID(device)).upper() != device.upper():
            raise ValueError("Invalid simulator identifier")
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid simulator identifier") from None
    owner_dir = bp.IOS_OWNERS / device.upper()
    if bp.IOS_OWNERS.is_symlink() or owner_dir.is_symlink():
        raise ValueError("Unsafe device ownership directory")
    owner_file = bp.IOS_OWNERS / str(device).upper() / "owner.json"
    if not device or owner_file.is_symlink():
        raise ValueError("Device owner unavailable")
    owner = json.loads(owner_file.read_text())
    if (owner.get("owner") != "frank" or owner.get("pid") != child["pid"]
            or owner.get("identity") != child["started"] or owner.get("root") != str(root.resolve())):
        raise ValueError("Device owner does not match launcher")
    socket_path = record.get("socket")
    if not socket_path or not module("bp_archive").abandoned_socket(socket_path):
        raise ValueError("Controller socket is not verified abandoned")
    ps = subprocess.run(["ps", "-axo", "uid=,pid=,pgid="], capture_output=True, text=True, timeout=5, check=True)
    members = []
    for line in ps.stdout.splitlines():
        uid, number, group = map(int, line.split())
        if group == child["pgid"]:
            if uid != os.getuid():
                raise ValueError("Process group contains another user")
            members.append(number)
    if child["pid"] not in members:
        raise ValueError("Launcher is absent")
    evidence = dict(hub=str(hub), record=record, child=child, device=device, members=sorted(members))
    return dict(evidence, id=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16])


def apply(bp, roots, hub, plan_id):
    proposed = plan(bp, roots, hub)
    if proposed["id"] != plan_id or not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Plan changed or terminal unavailable")
    if input(f"Type STOP {plan_id} to stop Frank and shut down its simulator: ").strip() != f"STOP {plan_id}":
        raise ValueError("Approval declined")
    if plan(bp, roots, hub) != proposed:
        raise ValueError("Process evidence changed")
    os.killpg(proposed["child"]["pgid"], signal.SIGTERM)
    resources = module("bp_resources")
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if resources.group_absent(proposed["child"]):
            break
        time.sleep(.25)
    else:
        raise ValueError("Launcher group remains; preserve the record and inspect before retrying")
    device = proposed["device"]
    owner_file = bp.IOS_OWNERS / device.upper() / "owner.json"
    if owner_file.parent.is_symlink() or owner_file.is_symlink():
        raise ValueError("Device ownership changed; preserve the simulator")
    if owner_file.exists():
        owner = json.loads(owner_file.read_text())
        if (owner.get("owner") != "frank" or owner.get("pid") != proposed["child"]["pid"]
                or owner.get("identity") != proposed["child"]["started"]
                or owner.get("root") != proposed["record"]["identity"].get("root")):
            raise ValueError("Device ownership changed; preserve the simulator")
        subprocess.run(["xcrun", "simctl", "shutdown", device], check=False, timeout=30)
        if not resources.device_shutdown(device):
            raise ValueError("Simulator shutdown unverified; preserve the record")
        root = bp.frank_checkout(roots)
        subprocess.run([sys.executable, str(roots["mobile"] / "scripts/ios-device-owner.py"),
                        "reconcile", device, "frank", "-", str(root.resolve())], check=True, timeout=15)
    elif not resources.device_shutdown(device):
        raise ValueError("Device ownership disappeared before shutdown was verified; preserve the simulator")
    print("Frank launcher stopped. Recheck the reset plan for record archival.")
    return 0
