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
    lines = ["Local diagnostics"]
    if report["issues"]:
        lines += [f"  ! {message}" for _, message in report["issues"]]
    if components:
        lines += ["", "Inspect next"] + [f"  ./bp fix inspect {c}" for c in components]
    else:
        lines += ["  No ownership issues detected by local checks."]
    lines += ["", "No changes made."]
    return "\n".join(lines)


def main(bp, roots, args):
    from importlib import import_module
    dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
    if args and not (len(args) == 2 and args[0] == "inspect" and args[1] in COMPONENTS or
                     len(args) == 3 and args[0] == "repair" and args[1] in COMPONENTS and args[2] == "--plan"):
        print("Usage: ./bp fix [inspect <component> | repair <component> --plan]")
        return 2
    report = dashboard.collect(bp, roots)
    print(summary(report) if not args else inspect(report, args[1]) if args[0] == "inspect"
          else repair_plan(report, args[1]))
    return 0
