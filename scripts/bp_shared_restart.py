"""Restart exact stopped peer containers without transferring ownership."""
import hashlib
import json
import subprocess
import sys

if __package__:
    from .bp_fix import module, owner_context
else:
    from bp_fix import module, owner_context


def plan(bp, roots):
    dashboard = module("bp_dashboard")
    candidates = [l for l in dashboard.collect(bp, roots)["leases"] if l["component"] == "shared"]
    if len(candidates) != 1:
        raise ValueError("Exactly one recorded shared owner is required")
    lease = candidates[0]
    identity = lease["record"].get("identity", {})
    root = roots["server"]
    current = bp._identity(root, "shared", "normal")
    if not module("bp_resources").checkout_continuity(root, root, identity, current):
        raise ValueError("Backend checkout continuity is unverified")
    runtime = bp._shared_runtime(root)
    if (identity.get("compose_project") not in (runtime["project"], f"beerpassport-frank-{__import__('os').getuid()}")
            or identity.get("postgres_port", identity.get("port")) != runtime["postgres_port"]
            or identity.get("api_port") != runtime["api_port"]):
        raise ValueError("Shared project or ports changed")
    rows = bp._owned_compose_snapshot(root, identity)
    if not rows or {r["service"] for r in rows} != {"postgres", "api"} or any(r["running"] for r in rows):
        raise ValueError("Exact stopped containers could not be verified")
    if any(bp._port_state(p) != "free" for p in (runtime["postgres_port"], runtime["api_port"])):
        raise ValueError("Shared ports are occupied or unavailable")
    # The owning hub must still contain the identical record.
    with owner_context(bp, lease):
        if bp._read_lease("shared") != lease["record"]:
            raise ValueError("Shared owner changed")
    evidence = dict(hub=lease["hub"], record=lease["record"], rows=rows, current=current)
    return dict(evidence, id=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16])


def apply(bp, roots, plan_id):
    proposed = plan(bp, roots)
    if proposed["id"] != plan_id or not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Changed plan or interactive approval unavailable")
    if input(f"Type RESTART {plan_id} to approve: ").strip() != f"RESTART {plan_id}":
        raise ValueError("Approval declined")
    with owner_context(bp, {"hub": proposed["hub"]}), bp._paired_ios_guard(include_legacy=True), bp._component_lock("shared"):
        # Revalidate from the calling hub, where the complete owner inventory is visible.
        if bp._read_lease("shared") != proposed["record"]:
            raise ValueError("Shared owner changed")
        identity = proposed["record"]["identity"]
        current = bp._identity(roots["server"], "shared", "normal")
        if not module("bp_resources").checkout_continuity(roots["server"], roots["server"], identity, current):
            raise ValueError("Checkout changed")
        rows = bp._owned_compose_snapshot(roots["server"], identity)
        runtime = bp._shared_runtime(roots["server"])
        if rows != proposed["rows"] or any(bp._port_state(p) != "free" for p in
                                          (runtime["postgres_port"], runtime["api_port"])):
            raise ValueError("Containers or ports changed")
        for service in ("postgres", "api"):
            cid = next(r["id"] for r in rows if r["service"] == service)
            subprocess.run(["docker", "start", cid], check=True, timeout=30)
        ready = bp._wait_compose_ready(roots["server"], runtime["compose"], identity["compose_project"],
                                      postgres_port=runtime["postgres_port"], api_port=runtime["api_port"])
        if not bp._compose_healthy(ready) or not bp._api_healthy(runtime["api_port"]):
            raise ValueError("Restarted containers did not become healthy; inspect before retrying")
    print("Verified shared containers restarted; original ownership retained.")
    return 0
