"""Read-only diagnostics and repair plans for local ownership records."""
from pathlib import Path
import shlex

COMPONENTS = ("auth", "mobile", "admin", "franksim", "shared")


def owner_command(lease, command):
    """Name the checkout that owns the record before suggesting a command."""
    hub = Path(lease["hub"])
    if not hub.is_dir() or not (hub / "bp").is_file() or not (hub / ".git").exists():
        return "Owning checkout is unavailable. Preserve the record and restore access to " + str(hub)
    if hub.resolve() == Path(__file__).resolve().parents[1]:
        return command
    return "./bp --owner-hub " + shlex.quote(str(hub)) + " " + command.removeprefix("./bp ")


def inspect(report, component):
    resources = {r["name"]: r for r in report["resources"]}
    names = {"auth": ("Auth Emulator",), "mobile": ("Codex iOS",),
             "admin": ("Admin",), "franksim": ("Frank iOS",),
             "shared": ("PostgreSQL", "Backend API")}[component]
    leases = [l for l in report["leases"] if l["component"] == component]
    lines = [f"Inspect {component}"]
    for name in names:
        r = resources[name]
        lines.append(f"  {name} · {r['state']} · {r['owner']} · {r['access']}")
    if not leases:
        lines.append("  No hub lease recorded.")
    for l in leases:
        evidence = ("verified live" if l["verified"] else
                    f"container match / {l['container_state']}" if l["container_match"] else "unverified")
        lines.append(f"  Hub: {l['hub']} · {evidence}")
    if component == "auth" and report.get("auth_evidence"):
        from importlib import import_module
        auth = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
        lines.append(auth.describe(report["auth_evidence"]))
    if component == "auth" and resources["Auth Emulator"]["state"] == "Responding":
        lines.append("  Auth endpoints respond. Emulator compatibility and shutdown ownership are unverified.")
    for lease in leases:
        lines.append("  Inspect record: " + owner_command(lease, f"./bp fix archive {component} --plan"))
    if not leases:
        lines.append("  No record to archive. Preserve any unverified listeners.")
    return "\n".join(lines)


def repair_plan(report, component):
    if component == "auth" and report.get("auth_evidence"):
        from importlib import import_module
        auth = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
        p = report["auth_evidence"]
        lines = [auth.describe(p)]
        if p["blockers"]:
            lines.append("No restart is offered. Preserve the saved export and inspect the owning record.")
            for lease in report["leases"]:
                if lease["component"] == "auth":
                    lines.append("  " + owner_command(lease, "./bp fix archive auth --plan"))
            lines.append("Verify any borrowers before stopping their sessions. No changes made.")
            lines.append("Automatic lease repair is not supported.")
        return "\n".join(lines)
    lines = [f"Repair plan · {component}", inspect(report, component), "", "Recommended steps"]
    if component == "shared":
        lines += ["  Check the owning hub and recorded container IDs.",
                  "  Inspect the backend revision before deciding whether to restart.",
                  "  Stop only from the owning hub after checking borrowers.",
                  "  ./bp status --owners",
                  "  ./bp down --owned shared  (only when safe to stop)"]
    elif component == "auth":
        lines += ["  Verify the Auth listener and its controller before considering reuse.",
                  "  Inspect the recorded controller and its owning hub before shutdown.",
                  "  Preserve the record until the emulator and controller are reconciled.",
                  "  ./bp status --owners"]
    else:
        lines += ["  Inspect the owning hub and the associated launcher/device.",
                  "  Stop a verified session from its owning hub if it is no longer needed.",
                  "  Reconcile stale records only after confirming the resources are absent."]
        if component == "franksim":
            lines += ["  ./bp franksim status", "  ./bp franksim stop  (verified session only)"]
        else:
            lines += ["  ./bp status --owners", f"  ./bp down --owned {component}  (verified session only)"]
    lines += ["", "No changes made. Automatic lease repair is not supported."]
    for lease in report["leases"]:
        if lease["component"] == component:
            lines.append("Record plan: " + owner_command(lease, f"./bp fix archive {component} --plan"))
    return "\n".join(lines)


def summary(report):
    components = [c for c in COMPONENTS if any(l["component"] == c and not l["verified"] and not l["container_match"]
                  for l in report["leases"])]
    if (any(r["state"] in ("Unknown", "Conflict", "Unhealthy") for r in report["resources"][:2]) or
        any("Backend checkout differs" in message for _, message in report["issues"])):
        if "shared" not in components:
            components.append("shared")
    if not components:
        components = [c for c, names in (("auth", ("Auth Emulator",)), ("admin", ("Admin",)),
                      ("franksim", ("Frank iOS",)), ("mobile", ("Codex iOS",)))
                      if any(r["name"] in names and r["access"] == "Preserve" for r in report["resources"])]
    lines = ["Local diagnostics · prioritized worklist"]
    items = []
    for lease in report["leases"]:
        if lease.get("invalid"):
            items.append("  1. Conflict: unreadable record. Preserve it and inspect the hub.")
        elif lease["component"] == "shared" and lease.get("container_match"):
            items.append("  Shared stack recorded at " + lease["hub"] + ". If shutdown is needed, check " +
                         owner_command(lease, "./bp down --force shared --plan"))
        elif lease.get("verified") or lease.get("container_match"):
            if lease.get("container_state") == "stopped" or lease.get("state") == "stopped":
                items.append("  2. Stopped session: resources may remain. Inspect before archival.")
        elif _record_exited(lease.get("record", {})):
            items.append(f"  3. Stale record (controller exited): {lease['component']} at {lease['hub']}. "
                         "Verify resource absence with " +
                         owner_command(lease, "./bp fix archive " + lease["component"] + " --plan"))
        else:
            items.append(f"  1. Orphan or conflict: {lease['component']} at {lease['hub']}. "
                         "Preserve processes. Inspect with " +
                         owner_command(lease, "./bp fix inspect " + lease["component"]))

    lines += sorted(items)
    if report["issues"]:
        lines += [f"  ! {message}" for _, message in report["issues"]]
    if components:
        commands = []
        for component in components:
            owners = [l for l in report["leases"] if l["component"] == component]
            commands.extend(owner_command(l, f"./bp fix inspect {component}") for l in owners)
            if not owners:
                commands.append(f"./bp fix inspect {component}")
        lines += ["", "Inspect next"] + ["  " + c for c in dict.fromkeys(commands)]
    else:
        lines += ["  No ownership issues detected by local checks."]
    lines += ["", "No changes made."]
    return "\n".join(lines)


def _record_exited(record):
    import os
    pid = record.get("manager_pid")
    if type(pid) is not int or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except OSError:
        pass
    return False


def reset_plan(report, auth):
    """A read-only sequence of existing guarded operations, never a bulk shutdown."""
    lines = ["Guided local reset · plan only", "Resources and recorded owners"]
    for resource in report["resources"]:
        lines.append(f"  {resource['name']}: {resource['state']} · {resource['owner']} · {resource['access']}")
    lines += ["Records"]
    for lease in report["leases"]:
        lines.append(f"  {lease['component']}: {lease['hub']} · " +
                     ("controller verified" if lease["verified"] else "recorded / unverified"))
    if not report["leases"]:
        lines.append("  None recorded")
    lines.append("Possible borrowers")
    for borrower in auth.get("borrowers", []):
        lines.append("  " + str(borrower.get("component", "unknown")) + " · " +
                     str(borrower.get("hub") or borrower.get("owner") or borrower.get("record") or "unknown") +
                     " · " + str(borrower.get("pid_state") or borrower.get("state", "unverified")))
    if not auth.get("borrowers"):
        lines.append("  None verified")
    lines += ["Data preservation",
              f"  Auth export: {auth['saved_export']['state']} · {auth['saved_export']['path']}",
              "  Preserve Auth backups, database volumes and all unverified processes.",
              "Steps"]
    order = {"mobile": 0, "franksim": 0, "admin": 0, "auth": 1, "shared": 2}
    for lease in sorted(report["leases"], key=lambda l: order[l["component"]]):
        component = lease["component"]
        lines.append("  Inspect " + owner_command(lease, "./bp fix inspect " + component))
        if lease["verified"] and component == "franksim":
            lines.append("  If no longer needed, recheck and stop: " +
                         owner_command(lease, "./bp franksim stop"))
        elif lease["verified"] and component == "auth":
            lines.append("  Preserve and verify a live Auth export before any approved shutdown.")
            lines.append("  Inspect recovery prerequisites: " +
                         owner_command(lease, "./bp fix repair auth --plan"))
        elif lease["verified"] and component in ("mobile", "admin"):
            lines.append("  If no longer needed, recheck and stop: " +
                         owner_command(lease, "./bp down --owned " + component))
        else:
            lines.append("  Check whether archival is safe: " +
                         owner_command(lease, "./bp fix archive " + component + " --plan"))
    if any(l["component"] == "shared" for l in report["leases"]):
        for lease in report["leases"]:
            if lease["component"] == "shared":
                lines.append("  After resolving borrowers, check shared shutdown: " +
                             owner_command(lease, "./bp down --force shared --plan"))
    if any(not l["verified"] for l in report["leases"]) or auth["blockers"]:
        lines.append("Reset blocked until unverified records, listeners and borrowers are resolved.")
    lines += ["  Blocker: " + b for b in auth["blockers"]]
    lines += ["  Check: " + message for _, message in report["issues"]]
    lines += ["  Review each generated plan and approve only verified actions interactively.",
              "  Re-run ./bp fix and ./bp status after each change. No changes made."]
    return "\n".join(lines)


def main(bp, roots, args):
    from importlib import import_module
    dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
    auth = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
    archive = import_module(".bp_archive", __package__) if __package__ else import_module("bp_archive")
    try:
        if args == ["reset", "--plan"]:
            report = dashboard.collect(bp, roots)
            try:
                evidence = auth.evidence(bp, roots)
            except (OSError, ValueError, RuntimeError):
                evidence = dict(saved_export=auth.saved_export(roots["mobile"]),
                                blockers=["Auth evidence is unavailable"])
                print("Auth evidence could not be verified. Preserve all records and exports.")
            print(reset_plan(report, evidence))
            return 0
        if args == ["resume", "auth", "--plan"]:
            return auth.resume(bp, roots)
        if len(args) == 4 and args[:3] == ["resume", "auth", "--apply"]:
            return auth.resume(bp, roots, args[3])
        if len(args) == 4 and args[:3] == ["repair", "auth", "--apply"]:
            return auth.apply(bp, roots, args[3])
        if len(args) in (3, 4) and args[0] == "archive" and args[1] in COMPONENTS:
            if args[2:] == ["--plan"]:
                p = archive.plan(bp, roots, args[1])
                print("Archive plan: " + p["id"] + "\nRecord: " + p["path"] +
                      "\nCheckout: " + p["checkout"] + " · Ports: " + str(p["ports"]) +
                      "\n" + p["limitations"] + "\nApply: ./bp fix archive " + args[1] + " --apply " + p["id"])
                return 0
            if len(args) == 4 and args[2] == "--apply":
                return archive.apply(bp, roots, args[1], args[3])
        if args and not (len(args) == 2 and args[0] == "inspect" and args[1] in COMPONENTS or
                         len(args) == 3 and args[0] == "repair" and args[1] in COMPONENTS and args[2] == "--plan"):
            print("Usage: ./bp fix [reset --plan | inspect <component> | repair <component> --plan | repair auth --apply <plan-id> | archive <component> --plan|--apply <plan-id>]")
            return 2
        report = dashboard.collect(bp, roots)
        if args and args[1] == "auth":
            report["auth_evidence"] = auth.evidence(bp, roots)
            if getattr(bp, "SELECTED_HUB", None) is not None:
                report["auth_evidence"]["owner_selected"] = True
        print(summary(report) if not args else inspect(report, args[1]) if args[0] == "inspect"
              else repair_plan(report, args[1]))
        return 0
    except (ValueError, OSError, RuntimeError, EOFError) as error:
        import sys
        print("bp: recovery: " + str(error), file=sys.stderr)
        return 3
