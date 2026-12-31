"""Read-only diagnostics and repair plans for local ownership records."""

COMPONENTS = ("auth", "mobile", "admin", "franksim", "shared")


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
    lines.append(f"  Repair plan: ./bp fix repair {component} --plan")
    return "\n".join(lines)


def repair_plan(report, component):
    lines = [f"Repair plan · {component}", inspect(report, component), "", "Recommended steps"]
    if component == "shared":
        lines += ["  Check the owning hub and recorded container IDs.",
                  "  Inspect the backend revision before deciding whether to restart.",
                  "  Stop only from the owning hub after checking borrowers.",
                  "  ./bp status --owners",
                  "  ./bp down --owned shared  (only when safe to stop)"]
    elif component == "auth":
        lines += ["  Reuse the responding emulator when compatible.",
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
        elif lease.get("verified") or lease.get("container_match"):
            if lease.get("container_state") == "stopped" or lease.get("state") == "stopped":
                items.append("  2. Stopped session: resources may remain. Inspect before archival.")
        elif _record_exited(lease.get("record", {})):
            items.append(f"  3. Stale record: {lease['component']} at {lease['hub']}. "
                         "Verify absence with ./bp fix archive " + lease["component"] + " --plan.")
        else:
            items.append(f"  1. Orphan or conflict: {lease['component']} at {lease['hub']}. "
                         "Preserve processes and inspect the controller.")

    lines += sorted(items)
    if report["issues"]:
        lines += [f"  ! {message}" for _, message in report["issues"]]
    if components:
        lines += ["", "Inspect next"] + [f"  ./bp fix inspect {c}" for c in components]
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


def main(bp, roots, args):
    from importlib import import_module
    dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
    auth = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
    archive = import_module(".bp_archive", __package__) if __package__ else import_module("bp_archive")
    try:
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
            print("Usage: ./bp fix [inspect <component> | repair <component> --plan | repair auth --apply <plan-id> | archive <component> --plan|--apply <plan-id>]")
            return 2
        report = dashboard.collect(bp, roots)
        if args and args[1] == "auth":
            report["auth_evidence"] = auth.evidence(bp, roots)
        print(summary(report) if not args else inspect(report, args[1]) if args[0] == "inspect"
              else repair_plan(report, args[1]))
        return 0
    except (ValueError, OSError, RuntimeError, EOFError) as error:
        import sys
        print("bp: recovery: " + str(error), file=sys.stderr)
        return 3
