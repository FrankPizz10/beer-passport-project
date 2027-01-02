"""Guarded recovery for a Frank launcher whose controller exited."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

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
    if input(f"Type STOP {plan_id} to stop this Frank process group: ").strip() != f"STOP {plan_id}":
        raise ValueError("Approval declined")
    if plan(bp, roots, hub) != proposed:
        raise ValueError("Process evidence changed")
    os.killpg(proposed["child"]["pgid"], signal.SIGTERM)
    print("Termination requested for verified Frank group. Check device and record status before archival.")
    return 0
