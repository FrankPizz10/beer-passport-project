"""Read-only diagnostics and repair plans for local ownership records."""
from pathlib import Path
import shlex
import contextlib
import hashlib
import json
import sys

COMPONENTS = ("auth", "mobile", "admin", "franksim", "shared")


def module(name):
    from importlib import import_module
    return import_module("." + name, __package__) if __package__ else import_module(name)


@contextlib.contextmanager
def owner_context(bp, lease):
    """Select only a registered checkout of the same hub for guarded operations."""
    hub = Path(lease["hub"]).resolve()
    matches = [d for d, h in module("bp_dashboard")._hub_dirs(bp) if h.resolve() == hub]
    if len(matches) != 1 or bp.validate_repo({"hub": hub}, "hub"):
        raise ValueError("Owning hub is unavailable or unverified")
    directory = matches[0]
    gitfile = hub / ".git"
    actual = ((hub / gitfile.read_text().strip().removeprefix("gitdir: ")).resolve()
              if gitfile.is_file() else gitfile.resolve())
    if actual != directory.resolve():
        raise ValueError("Owning hub metadata changed")
    previous = bp.GIT_DIR, bp.RUNS, bp.LOCKS, bp.SELECTED_HUB
    try:
        bp.GIT_DIR, bp.RUNS, bp.LOCKS, bp.SELECTED_HUB = (
            directory, directory / "bp-runs", directory / "bp-locks", hub)
        yield
    finally:
        bp.GIT_DIR, bp.RUNS, bp.LOCKS, bp.SELECTED_HUB = previous


def shared_description(report):
    lines = ["Shared service evidence"]
    for item in report.get("shared_evidence", []):
        lines.append("  Project: " + item["project"])
        lines.append("  Ports: " + ", ".join(p + " " + s for p, s in item["ports"].items()))
        if item["containers"] is None:
            lines.append("  Docker inspection incomplete. Preserve containers and check the issue below.")
            for row in item.get("observations") or []:
                match = {True: "matches local", False: "differs from local", None: "unverified"}[row["config_matches"]]
                lines.append(f"  {row['service']} {row['id']} · "
                             f"{'running' if row['running'] else 'stopped'} · health {row['health']} · "
                             f"{row['source']} Compose · configuration {match} · "
                             f"loopback ports {row['loopback_ports']}")
                if row["expected_volume"] is not None:
                    lines.append("    Expected database volume: " +
                                 ("verified" if row["expected_volume"] else "not verified"))
                if row["config_matches"] is False:
                    lines.append("    Reuse is blocked. The owner must coordinate a restart after borrowers stop.")
        for row in item["containers"] or []:
            config = (" · legacy Compose file, effective hash matches local configuration"
                      if row["config_identity"] == "recognized-legacy-postgres" else "")
            lines.append(f"  {row['service']} {row['id'][:12]} · "
                         f"{'running' if row['running'] else 'stopped'} · health {row['health']}{config}")
            if row["service"] == "postgres":
                lines.append("    Expected loopback mapping and persistent volume verified.")
        if item["reusable"]:
            lines.append("  Healthy stack and API endpoint verified. ./bp up shared can borrow it without rebuilding.")
    if not any(s["reusable"] for s in report.get("shared_evidence", [])):
        lines.append("  No healthy stack verified. Inspect container state and ownership before starting.")
    lines += ["  Container IDs do not grant shutdown ownership. Stopped containers and volumes are preserved."]
    return "\n".join(lines)


def enrich_shared(bp, roots, report):
    if not report.get("shared_evidence"):
        return
    runtime = bp._shared_runtime(roots["server"])
    for item in report["shared_evidence"]:
        if item["containers"] is None:
            item["observations"] = module("bp_shared_inspect").observe(
                roots["server"].resolve(), runtime["compose"].resolve(), item["project"])


def owner_command(lease, command):
    """Name the checkout that owns the record before suggesting a command."""
    hub = Path(lease["hub"])
    if not hub.is_dir() or not (hub / "bp").is_file() or not (hub / ".git").exists():
        return "Owning checkout is unavailable. Preserve the record and restore access to " + str(hub)
    if hub.resolve() == Path(__file__).resolve().parents[1]:
        return command
    return "./bp --owner-hub " + shlex.quote(str(hub)) + " " + command.removeprefix("./bp ")


def inspect(report, component, bp=None, roots=None):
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
    if component == "shared":
        lines.append(shared_description(report))
        lines += ["  " + message for _, message in report["issues"] if
                  "Docker" in message or "PostgreSQL" in message or "API" in message]
        return "\n".join(lines)
    if component == "auth" and resources["Auth Emulator"]["state"] == "Responding":
        lines.append("  Auth endpoints respond. Emulator compatibility and shutdown ownership are unverified.")
    for lease in leases:
        if bp and component != "shared" and not lease["verified"]:
            proposal, error = archive_preview(bp, roots, lease)
            lines.append("  Archive ready for approval." if proposal else "  Archive held: " + error)
        elif component != "shared":
            lines.append("  Preserve the verified controller until its owner finishes the session.")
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
            items.append("  Shared stack recorded at " + lease["hub"] + ". Preserve its containers and volumes.")
        elif lease.get("verified") or lease.get("container_match"):
            if lease.get("container_state") == "stopped" or lease.get("state") == "stopped":
                items.append("  2. Stopped session: resources may remain. Inspect before archival.")
        elif _record_exited(lease.get("record", {})):
            items.append(f"  Stale record (controller exited): {lease['component']} at {lease['hub']}. "
                         "The recovery plan checks resource absence before offering archival.")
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
    lines += ["", "For ordered recovery, run ./bp fix reset --plan.",
              "Use ./bp fix reset in a terminal to approve eligible actions.", "No changes made."]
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


def archive_preview(bp, roots, lease):
    try:
        with owner_context(bp, lease):
            return module("bp_archive").plan(bp, roots, lease["component"]), None
    except (ValueError, OSError, RuntimeError) as error:
        return None, str(error)


def shared_launch_action(bp, roots, report):
    """Classify only states that the normal shared startup can safely handle."""
    runtime = bp._shared_runtime(roots["server"])
    lease = bp._read_lease("shared")
    project = (lease or {}).get("identity", {}).get("compose_project", runtime["project"])
    item = next((s for s in report.get("shared_evidence", []) if s["project"] == project), None)
    # A verified peer can be borrowed through the normal startup path.
    if not lease:
        try:
            peer = bp._peer_shared_snapshot(roots["server"])
        except (ValueError, OSError):
            peer = None
        if peer:
            return "reuse", None
    if not item or item.get("containers") is None:
        return "blocked", "Docker inspection is unavailable"
    if item.get("reusable"):
        if not lease:
            return "reuse", None
        identity = lease.get("identity", {})
        owned = bp._owned_compose_snapshot(roots["server"], identity)
        current = bp._identity(roots["server"], "shared", "normal")
        if (current and all(identity.get(k) == current.get(k) and identity.get(k) is not None
                            for k in ("root", "revision", "device", "inode"))
                and owned and sorted(r["id"] for r in owned) ==
                sorted(r["id"] for r in item["containers"]) and lease.get("state") != "stopping"):
            return "reuse", None
        return "blocked", "Shared ownership identity needs inspection"
    if any(s != "free" for s in item.get("ports", {}).values()) or not item.get("ports"):
        return "blocked", "Shared service ports are occupied or unverified"
    rows = item["containers"]
    if lease:
        identity = lease.get("identity", {})
        current = bp._identity(roots["server"], "shared", "normal")
        if (not current or any(identity.get(k) != current.get(k) or identity.get(k) is None
                               for k in ("root", "revision", "device", "inode"))
                or lease.get("state") == "stopping"):
            return "blocked", "Shared ownership identity needs inspection"
        owned = bp._owned_compose_snapshot(roots["server"], identity)
        if (owned and len(owned) == len(rows) and all(not r["running"] for r in owned)
                and sorted(r["id"] for r in owned) == sorted(r["id"] for r in rows)):
            return "restart", None
        return "blocked", "Shared lease and containers disagree"
    if rows:
        return "blocked", "Stopped containers have no verified local owner"
    return "start", None


def auth_reusable(bp, roots, auth):
    """Require a verified controller and matching listeners, including peer hubs."""
    return bool(auth.get("responding") and auth.get("controller") and auth.get("manager")
                and auth["controller"].get("root") == str(roots["mobile"].resolve())
                and all(auth.get(k) for k in ("process", "hub_process", "ui_process"))
                and all(module("bp_auth_recovery").descendant(auth[k], auth["manager"]["pid"])
                        for k in ("process", "hub_process", "ui_process"))
                and auth.get("controller_guard_verified", False))


def launch_evidence(bp, roots, report, auth):
    blockers = []
    if not isinstance(auth.get("responding"), bool) or "Auth evidence is unavailable" in auth.get("blockers", []):
        blockers.append("Auth evidence is unavailable")
    auth_leases = [l for l in report["leases"] if l["component"] == "auth"]
    if auth_leases and (len(auth_leases) != 1 or not auth_reusable(bp, roots, auth)):
        blockers.append("Auth session record is unresolved")
    if any(l["component"] not in ("shared", "auth") for l in report["leases"]):
        blockers.append("Reconcile session records first")
    if bp._paired_ios_status():
        blockers.append("A simulator ownership record remains")
    shared_action, shared_error = shared_launch_action(bp, roots, report)
    if shared_error:
        blockers.append(shared_error)
    force = module("bp_force")
    if not auth.get("responding") and any(not force._listener_absent(p) or
            not module("bp_resources").ipv6_listener_absent(p) for p in (9099, 4400, 4000)):
        blockers.append("Auth ports are occupied or cannot be inspected")
    if auth["saved_export"]["state"] != "present":
        blockers.append("A readable saved Auth export is required")
    if module("bp_auth_recovery").pending(bp):
        blockers.append("A pending Auth recovery must be resolved first")
    if auth.get("responding") and not auth_reusable(bp, roots, auth):
        blockers.append("Existing Auth controller or configuration is unverified")
    identity = bp._identity(roots["mobile"], "auth", "normal")
    if not identity:
        blockers.append("Mobile checkout identity is unavailable")
    effective_export = (auth.get("recovery_export") or {}).get("path") or auth["saved_export"]["path"]
    mode = "login"
    try:
        accounts = Path(effective_export) / "auth_export/accounts.json"
        if not accounts.is_symlink() and accounts.is_file():
            users = json.loads(accounts.read_text()).get("users", [])
            if any(u.get("localId") == "local-riley" and not u.get("disabled", False) for u in users):
                mode = "test"
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    data = dict(blockers=blockers, shared_action=shared_action,
                shared_approval=dict(action=shared_action,
                    evidence=report.get("shared_evidence", []),
                    leases=[l["record"] for l in report["leases"] if l["component"] == "shared" and l["here"]]),
                mode=mode, checkout=identity, export=auth["saved_export"],
                recovery_export=auth.get("recovery_export"),
                shared=report.get("shared_evidence", []),
                records=[dict(hub=l["hub"], component=l["component"],
                              record_hash=hashlib.sha256(json.dumps(l["record"], sort_keys=True).encode()).hexdigest())
                         for l in report["leases"]])
    return data, hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


def reset_plan(report, auth, bp=None, roots=None):
    lines = ["Guided local recovery", "1. Preserve data and identify dependencies",
             "  Auth export: " + auth["saved_export"]["state"] + " · " + auth["saved_export"]["path"],
             "  Database volumes, unknown processes and active sessions stay intact."]
    lines += [f"  {r['name']}: {r['state']} · controller {r['owner']}" for r in report["resources"]]
    for b in auth.get("borrowers", []):
        lines.append("  Possible borrower: " + str(b.get("component", "unknown")) + " · " +
                     str(b.get("pid_state") or b.get("state", "unverified")))
    lines.append("2. Reconcile records in dependency order")
    order = {"franksim": 0, "mobile": 0, "admin": 1, "auth": 2, "shared": 3}
    for lease in sorted(report["leases"], key=lambda l: order[l["component"]]):
        component = lease["component"]
        if component == "shared":
            lines.append("  Preserve shared record at " + lease["hub"] +
                         ". Existing containers and volumes are never archived by this flow.")
            continue
        if lease["verified"]:
            lines.append("  Active " + component + " at " + lease["hub"] +
                         ". Preserve it; its owner must finish the session before recovery.")
            continue
        proposal, error = archive_preview(bp, roots, lease) if bp else (None, "Evidence not checked")
        if proposal:
            lines.append("  Ready for approval · archive " + component + " at " + lease["hub"] +
                         " · " + ("legacy Git and absence evidence verified" if proposal["legacy"]
                                    else "resource absence verified"))
        else:
            lines.append("  Hold " + component + " at " + lease["hub"] + " · " + error)
            if component == "auth" and "borrower" in error:
                lines.append("    Reconcile the simulator or admin record first, then recheck Auth.")
    if not report["leases"]:
        lines.append("  No recorded sessions to reconcile.")
    lines.append("3. Reuse shared services")
    lines.append(shared_description(report))
    lines.append("4. Launch")
    if bp:
        data, _ = launch_evidence(bp, roots, report, auth)
        if not data["blockers"]:
            lines.append("  Ready for an approved Frank launch using the saved Auth export and existing stack · " +
                         ("Riley test mode" if data["mode"] == "test" else "normal login"))
        else:
            lines += ["  Hold: " + b for b in data["blockers"]]
    lines += ["  Run ./bp fix reset in a terminal to approve eligible archives and recheck launch readiness.",
              "  After a partial failure, rerun the plan. Archived records remain in private Git metadata."]
    return "\n".join(lines)


def reset_contract(bp, roots, report, auth):
    data, plan_id = launch_evidence(bp, roots, report, auth)
    blockers = [dict(code="shared_blocked" if "Shared" in b or "Docker" in b else
                     "session_unresolved" if "session" in b or "simulator" in b else
                     "auth_blocked" if "Auth" in b else "preflight_blocked", message=b)
                for b in data["blockers"]]
    actions = []
    for lease in report.get("leases", []):
        if lease["component"] == "franksim" and not lease["verified"]:
            try:
                proposal = module("bp_orphan").plan(bp, roots, lease["hub"])
                actions.append(dict(kind="stop_orphan_frank", hub=lease["hub"],
                                    plan_id=proposal["id"], requires_approval=True))
            except (OSError, ValueError, RuntimeError):
                pass
    try:
        proposal = module("bp_shared_restart").plan(bp, roots)
        actions.append(dict(kind="restart_shared", hub=proposal["hub"],
                            plan_id=proposal["id"], requires_approval=True))
    except (OSError, ValueError, RuntimeError):
        pass
    for lease in report.get("leases", []):
        if lease["component"] == "shared" or lease["verified"]:
            continue
        proposal, _ = archive_preview(bp, roots, lease)
        if proposal:
            actions.append(dict(kind="archive_record", component=lease["component"],
                                owner=lease["hub"], plan_id=proposal["id"], requires_approval=True))
    for borrower in auth.get("borrowers", []):
        if borrower.get("component") == "shared reservation" and borrower.get("record"):
            try:
                proposal = module("bp_reservations").plan(bp, borrower["record"])
            except (OSError, ValueError, RuntimeError):
                continue
            actions.append(dict(kind="archive_reservation", name=borrower["record"],
                                plan_id=proposal["id"], requires_approval=True))
    if not blockers:
        if data["shared_action"] in ("start", "restart"):
            actions.append(dict(kind=data["shared_action"] + "_shared", requires_approval=True))
        actions.append(dict(kind="launch_frank", requires_approval=True))
    return dict(status="blocked" if blockers else "ready", reason_codes=[b["code"] for b in blockers],
                blockers=blockers, actions=actions, requires_approval=bool(actions),
                can_launch=not blockers, next_command="./bp fix reset" if actions else None,
                plan_id=plan_id, shared_action=data["shared_action"])


def reset_summary(contract):
    lines = ["Local recovery · " + contract["status"].upper()]
    lines.extend("  " + b["message"] for b in contract["blockers"])
    if contract["actions"]:
        lines.extend("  " + a["kind"].replace("_", " ") for a in contract["actions"])
    lines.append("  Next: " + contract["next_command"] if contract["next_command"] else
                 "  Details: ./bp fix reset --plan --verbose")
    return "\n".join(lines)


def execute_reset(bp, roots, dashboard, auth):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("Guided recovery requires an interactive terminal")
    report = dashboard.collect(bp, roots)
    enrich_shared(bp, roots, report)
    evidence = auth.evidence(bp, roots)
    contract = reset_contract(bp, roots, report, evidence)
    module("bp_presentation").print_report(reset_summary(contract))
    for action in contract["actions"]:
        if action["kind"] == "stop_orphan_frank":
            module("bp_orphan").apply(bp, roots, action["hub"], action["plan_id"])
            return execute_reset(bp, roots, dashboard, auth)
    archived = False
    order = {"franksim": 0, "mobile": 0, "admin": 1, "auth": 2, "shared": 3}
    for lease in sorted(report["leases"], key=lambda l: order[l["component"]]):
        if lease["component"] == "shared" or lease["verified"]:
            continue
        proposal, error = archive_preview(bp, roots, lease)
        if not proposal:
            print("Paused " + lease["component"] + " · " + error)
            continue
        print("Archive only the stale " + lease["component"] + " record at " + lease["hub"] +
              ". No processes, exports or volumes will be changed.")
        with owner_context(bp, lease):
            module("bp_archive").apply(bp, roots, lease["component"], proposal["id"])
        archived = True
    evidence = auth.evidence(bp, roots)
    for borrower in evidence.get("borrowers", []):
        if borrower.get("component") != "shared reservation" or not borrower.get("record"):
            continue
        reservations = module("bp_reservations")
        try:
            proposal = reservations.plan(bp, borrower["record"])
        except (OSError, ValueError, RuntimeError):
            continue
        reservations.apply(bp, borrower["record"], proposal["id"])
        archived = True
    if archived:
        return execute_reset(bp, roots, dashboard, auth)
    for action in contract["actions"]:
        if action["kind"] == "restart_shared":
            module("bp_shared_restart").apply(bp, roots, action["plan_id"])
            return execute_reset(bp, roots, dashboard, auth)
    report = dashboard.collect(bp, roots)
    evidence = auth.evidence(bp, roots)
    data, plan_id = launch_evidence(bp, roots, report, evidence)
    if data["blockers"]:
        print("Launch paused: " + "; ".join(data["blockers"]))
        print("No launch performed. Run ./bp fix reset --plan for current evidence.")
        return 3
    print("Launch mode: " + ("Riley test" if data.get("mode") == "test" else "normal login") +
          ". Launch uses the existing shared stack and imports the saved Auth export. "
          "It may fetch the mobile release, install dependencies, build the native client and boot a free simulator.")
    if input("Type LAUNCH " + plan_id + " to approve: ").strip() != "LAUNCH " + plan_id:
        raise ValueError("Launch declined")
    checked = dashboard.collect(bp, roots)
    fresh, fresh_id = launch_evidence(bp, roots, checked, auth.evidence(bp, roots))
    if plan_id != fresh_id or fresh["blockers"]:
        raise ValueError("Launch evidence changed; rerun ./bp fix reset --plan")
    args = [] if data.get("mode") == "test" else ["18pm", "login"]
    return bp.franksim.main(bp, args, roots, approved_shared=data["shared_approval"])


def main(bp, roots, args):
    from importlib import import_module
    dashboard = import_module(".bp_dashboard", __package__) if __package__ else import_module("bp_dashboard")
    auth = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
    archive = import_module(".bp_archive", __package__) if __package__ else import_module("bp_archive")
    verbose = bool(args and args[-1] == "--verbose")
    if verbose:
        args = args[:-1]
    machine = bool(args and args[-1] == "--json")
    if machine:
        args = args[:-1]
        if not (not args or args == ["reset", "--plan"] or
                len(args) == 2 and args[0] == "inspect" and args[1] in COMPONENTS or
                len(args) == 3 and args[0] == "repair" and args[1] in COMPONENTS and args[2] == "--plan"):
            print("bp: --json supports read-only fix reports and plans only", file=sys.stderr)
            return 2

    def emit(text, report, contract=None):
        if machine:
            print(json.dumps(dict(schema_version=1, command=["fix", *args], text=text,
                resources=[{k: r.get(k) for k in ("name", "state", "owner", "access")}
                           for r in report.get("resources", [])],
                issues=report.get("issues", []), **(contract or {}))))
        else:
            module("bp_presentation").print_report(text)
    try:
        if args == ["reset"]:
            return execute_reset(bp, roots, dashboard, auth)
        if args == ["reset", "--plan"]:
            report = dashboard.collect(bp, roots)
            enrich_shared(bp, roots, report)
            try:
                evidence = auth.evidence(bp, roots)
            except (OSError, ValueError, RuntimeError):
                evidence = dict(saved_export=auth.saved_export(roots["mobile"]),
                                blockers=["Auth evidence is unavailable"])
                print("Auth evidence could not be verified. Preserve all records and exports.", file=sys.stderr)
            contract = reset_contract(bp, roots, report, evidence)
            emit(reset_plan(report, evidence, bp, roots) if verbose else reset_summary(contract), report, contract)
            return 0
        if len(args) in (3, 4) and args[0] == "orphan-frank":
            orphan = module("bp_orphan")
            if args[2:] == ["--plan"]:
                print(json.dumps(orphan.plan(bp, roots, args[1]), indent=2))
                return 0
            if len(args) == 4 and args[2] == "--apply":
                return orphan.apply(bp, roots, args[1], args[3])
        if args == ["restart-shared", "--plan"]:
            print(json.dumps(module("bp_shared_restart").plan(bp, roots), indent=2))
            return 0
        if len(args) == 3 and args[:2] == ["restart-shared", "--apply"]:
            return module("bp_shared_restart").apply(bp, roots, args[2])
        if len(args) in (3, 4) and args[0] == "reservation":
            reservations = module("bp_reservations")
            if args[2:] == ["--plan"]:
                print(json.dumps(reservations.plan(bp, args[1]), indent=2))
                return 0
            if len(args) == 4 and args[2] == "--apply":
                return reservations.apply(bp, args[1], args[3])
        if args == ["resume", "auth", "--plan"]:
            return auth.resume(bp, roots)
        if len(args) == 4 and args[:3] == ["resume", "auth", "--apply"]:
            return auth.resume(bp, roots, args[3])
        if len(args) == 4 and args[:3] == ["repair", "auth", "--apply"]:
            return auth.apply(bp, roots, args[3])
        if len(args) in (3, 4) and args[0] == "archive" and args[1] in COMPONENTS:
            if args[2:] == ["--plan"]:
                p = archive.plan(bp, roots, args[1])
                prefix = ("./bp --owner-hub " + shlex.quote(str(bp.SELECTED_HUB))
                          if getattr(bp, "SELECTED_HUB", None) else "./bp")
                module("bp_presentation").print_report("Archive plan: " + p["id"] + "\nRecord: " + p["path"] +
                      "\nCheckout: " + p["checkout"] + " · Ports: " + str(p["ports"]) +
                      "\n" + p["limitations"] + "\nApply: " + prefix + " fix archive " + args[1] + " --apply " + p["id"])
                return 0
            if len(args) == 4 and args[2] == "--apply":
                return archive.apply(bp, roots, args[1], args[3])
        if args and not (len(args) == 2 and args[0] == "inspect" and args[1] in COMPONENTS or
                         len(args) == 3 and args[0] == "repair" and args[1] in COMPONENTS and args[2] == "--plan"):
            print("Usage: ./bp fix [reset --plan | inspect <component> | repair <component> --plan | repair auth --apply <plan-id> | archive <component> --plan|--apply <plan-id>]")
            return 2
        report = dashboard.collect(bp, roots)
        if args == ["inspect", "shared"]:
            enrich_shared(bp, roots, report)
        if args and args[1] == "auth":
            report["auth_evidence"] = auth.evidence(bp, roots)
            if getattr(bp, "SELECTED_HUB", None) is not None:
                report["auth_evidence"]["owner_selected"] = True
        emit(summary(report) if not args else inspect(report, args[1], bp, roots) if args[0] == "inspect"
             else repair_plan(report, args[1]), report)
        return 0
    except (ValueError, OSError, RuntimeError, EOFError) as error:
        print("bp: recovery: " + str(error), file=sys.stderr)
        return 3
