"""Read-only operational dashboard. Ownership labels describe evidence, not Git authorship."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess

COLORS = {"good": "32", "info": "1", "borrow": "35", "warn": "33",
          "bad": "31"}
COMPONENTS = ("shared", "auth", "mobile", "admin", "franksim")


def paint(value, tone, color):
    # Muted text uses the terminal foreground, which adapts to its theme.
    return f"\033[{COLORS[tone]}m{value}\033[0m" if color and tone in COLORS else value


def table(headers, rows, color):
    # Cells are (text, tone) pairs. Measure before adding terminal escapes.
    widths = [max([len(header)] + [len(str(row[i][0])) for row in rows])
              for i, header in enumerate(headers)]
    if rows and sum(widths) + 2 * (len(widths) - 1) > shutil.get_terminal_size((100, 24)).columns:
        lines = []
        for row in rows:
            if lines:
                lines.append("")
            for i, (value, tone) in enumerate(row):
                label = "" if i == 0 else headers[i] + ": "
                lines.append(("  " if i else "") + label + paint(str(value), tone, color))
        return "\n".join(lines)
    lines = ["  ".join(header.ljust(widths[i]) for i, header in enumerate(headers))]
    lines.append("  ".join("─" * width for width in widths))
    for row in rows:
        cells = []
        for i, (value, tone) in enumerate(row):
            value = str(value)
            cells.append(paint(value, tone, color) + " " * (widths[i] - len(value)))
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def _read_record(path):
    try:
        if path.is_symlink():
            return None
        value = json.loads(path.read_text())
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def _hub_dirs(bp):
    """Return Git metadata directories and their corresponding hub worktrees."""
    common = bp.COMMON_GIT_DIR
    yield common, common.parent
    try:
        entries = list((common / "worktrees").iterdir())
    except OSError:
        return
    for directory in entries:
        try:
            if directory.is_symlink() or not directory.is_dir():
                continue
            gitfile = Path((directory / "gitdir").read_text().strip())
            if not gitfile.is_absolute():
                gitfile = directory / gitfile
            if gitfile.name == ".git" and gitfile.is_file():
                yield directory, gitfile.parent.resolve()
        except OSError:
            continue


def _manager_matches(directory, component, lease, bp):
    """Observe an existing held guard without creating or writing lock files."""
    identity = lease.get("identity")
    if (not lease.get("created") or not lease.get("run_id") or
        not isinstance(identity, dict) or not identity.get("root") or
        any(identity.get(k) is None for k in ("device", "inode")) or
        not all(isinstance(lease.get(k), str) and lease[k] for k in ("socket", "session")) or
        not isinstance(lease.get("manager_pid"), int) or lease["manager_pid"] <= 0 or
        not bp._pid_exists(lease["manager_pid"])):
        return False
    lock = directory / "bp-locks" / (component + ".service.lock")
    owner = _read_record(lock)
    if not owner or any(owner.get(k) != lease.get(k) for k in ("run_id", "manager_pid")):
        return False
    try:
        with lock.open("r") as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            fcntl.flock(stream, fcntl.LOCK_UN)
    except OSError:
        pass
    return False


def _pid_exited(record):
    pid = record.get("manager_pid")
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except OSError:
        pass
    return False


def collect(bp, roots):
    devices = bp._paired_ios_status()
    leases = []
    for directory, hub in _hub_dirs(bp):
        for component in COMPONENTS:
            path = directory / "bp-runs" / (component + ".json")
            if not path.exists():
                continue
            record = _read_record(path)
            identity = (record or {}).get("identity") or {}
            if not isinstance(identity, dict):
                identity = {}
            verified = bool(record and component != "shared" and
                            _manager_matches(directory, component, record, bp))
            leases.append(dict(component=component, hub=str(hub), here=directory == bp.GIT_DIR,
                               identity=identity, verified=verified,
                               container_match=False, container_state=None, shutdown_candidate=False,
                               invalid=not bool(record), state=(record or {}).get("state", "recorded"),
                               record=record or {}))

    resources = []
    issues = []
    server_ok = bp._status_server_valid(roots["server"])
    snapshots = []
    projects = []
    docker_diagnostics = []
    if server_ok:
        runtime = bp._shared_runtime(roots["server"])
        projects = [runtime["project"], f"beerpassport-frank-{os.getuid()}"]
        for project in projects:
            snapshots.append(bp._compose_snapshot(roots["server"], runtime["compose"], project,
                             allow_legacy_postgres=True, postgres_port=runtime["postgres_port"],
                             api_port=runtime["api_port"], diagnostics=docker_diagnostics))
    if not server_ok:
        issues.append(("warn", "Server checkout identity could not be verified; shared services were not inspected."))
    elif any(snapshot is None for snapshot in snapshots):
        issues.append(("warn", "Docker inspection was incomplete. Shared service ownership may be unknown. " +
                       " ".join(dict.fromkeys(docker_diagnostics))))

    shared_leases = [lease for lease in leases if lease["component"] == "shared"]
    complete = server_ok and all(snapshot is not None for snapshot in snapshots)
    ambiguous = any(not l["record"].get("created") or not isinstance(l["identity"].get("containers"), list)
                    or not l["identity"].get("containers") or not l["identity"].get("root")
                    or not l["identity"].get("compose_project")
                    or not all(isinstance(i, str) for i in l["identity"].get("containers"))
                    for l in shared_leases)
    if ambiguous:
        issues.append(("warn", "A shared ownership record is ambiguous. Preserve services until it is inspected."))
    current = bp._identity(roots["server"], "shared", "normal") if server_ok and shared_leases else None
    for service, label, port in (("postgres", "PostgreSQL", "54329"), ("api", "Backend API", "3000")):
        found = [(snapshot, row) for snapshot in snapshots if snapshot is not None
                 for row in snapshot if row["service"] == service]
        running = [(snapshot, row) for snapshot, row in found if row["running"]]
        if running:
            found = running
        if len(found) > 1:
            resources.append(dict(name=label, state="Conflict" if running else "Stopped",
                                  owner="Unknown", access="Preserve", port=port))
            issues.append(("bad" if running else "warn",
                           f"Multiple {'running' if running else 'stopped'} {label} containers match the local projects."))
            continue
        if not found:
            state = "Unknown" if not complete or ambiguous else "Stopped"
            resources.append(dict(name=label, state=state, owner="Unknown" if not complete or ambiguous else "—",
                                  access="Preserve" if not complete or ambiguous else "—", port=port))
            continue
        snapshot, row = found[0]
        project = projects[next(i for i, s in enumerate(snapshots) if s is snapshot)]
        matching = []
        related = []
        for lease in shared_leases:
            identity = lease["identity"]
            ids = identity.get("containers") or []
            if isinstance(ids, list) and any(r["id"] in ids for r in snapshot):
                related.append(lease)
            if (isinstance(ids, list) and all(isinstance(i, str) for i in ids) and
                lease["record"].get("created") and row["id"] in ids and
                sorted(ids) == sorted(r["id"] for r in snapshot) and
                identity.get("root") == str(roots["server"].resolve()) and
                identity.get("compose_project") == project):
                matching.append(lease)
        owner = ("This hub" if matching[0]["here"] else "Other hub") if len(matching) == 1 else "Unmanaged" if not matching else "Conflict"
        if not complete or ambiguous or len(matching) > 1 or len(related) != len(matching):
            conflict = len(related) > 1
            resources.append(dict(name=label, state="Conflict" if conflict else "Unknown",
                                  owner="Conflict" if conflict else "Unknown", access="Preserve", port=port))
            if conflict:
                issues.append(("bad", f"Multiple hub leases reference {label}. Preserve services."))
            continue
        if len(matching) == 1:
            lease = matching[0]
            lease["container_match"] = True
            current_config = all(r.get("config_identity") == "current" for r in snapshot)
            same_checkout = bool(current and all(current.get(k) is not None and
                                 lease["identity"].get(k) == current.get(k) for k in ("root", "device", "inode")))
            live_set = ({r["service"] for r in snapshot} == {"postgres", "api"}
                        and all(r["running"] for r in snapshot) and current_config and same_checkout
                        and lease["state"] not in ("stopping", "stopped"))
            lease["verified"] = live_set
            lease["container_state"] = ("live" if live_set else "stopped"
                                        if not any(r["running"] for r in snapshot) else "unverified live")
            runtime = bp._shared_runtime(roots["server"])
            ports_match = (lease["identity"].get("postgres_port", lease["identity"].get("port", runtime["postgres_port"]))
                           == runtime["postgres_port"] and
                           lease["identity"].get("api_port", runtime["api_port"]) == runtime["api_port"])
            lease["shutdown_candidate"] = bool(same_checkout and current_config and ports_match and lease["state"] != "stopping" and
                all(current.get(k) is not None for k in ("root", "revision", "device", "inode")) and
                all(lease["identity"].get(k) == current.get(k) for k in ("root", "revision", "device", "inode")))
            revision = matching[0]["identity"].get("revision")
            if current and revision and revision != current.get("revision"):
                warning = "Backend checkout differs from the recorded revision. Running image source is unknown."
                if ("warn", warning) not in issues:
                    issues.append(("warn", warning))
        borrowable = (owner == "Other hub" and matching[0]["verified"] and bp._compose_healthy(snapshot)
                      and bp._api_healthy(3000))
        access = "Owned here" if owner == "This hub" else "Borrowable" if borrowable else "Preserve"
        state = "Running" if row["running"] else "Stopped"
        if not row["running"] and len(matching) == 1:
            owner += " (recorded)"
            access = "Recorded here" if matching[0]["here"] and matching[0]["shutdown_candidate"] else "Preserve"
        elif len(matching) == 1 and not matching[0]["verified"]:
            owner, access = "Unknown", "Preserve"
        if row["running"] and row.get("health") not in ("healthy", "none"):
            state = "Unhealthy"
        resources.append(dict(name=label, state=state, owner=owner, access=access, port=port))
        if owner in ("Unmanaged", "Conflict"):
            issues.append(("warn", f"{label} has {owner.lower()} ownership. Preserve it."))

    shared_evidence = []
    if server_ok:
        for project, snapshot in zip(projects, snapshots):
            shared_evidence.append(dict(project=project, default=project == runtime["project"], containers=snapshot,
                reusable=bool(bp._compose_healthy(snapshot) and bp._api_healthy(runtime["api_port"])),
                ports={str(p): bp._port_state(p) for p in (runtime["postgres_port"], runtime["api_port"])}))
    provenance = None
    api_rows = [row for snapshot in snapshots if snapshot is not None
                for row in snapshot if row["service"] == "api" and row["running"]]
    if len(api_rows) == 1:
        from importlib import import_module
        module = import_module(".bp_provenance", __package__) if __package__ else import_module("bp_provenance")
        provenance = module.inspect(roots["server"], api_rows[0]["id"], module.inputs(roots["server"]))
        if provenance["state"] != "matching":
            issues.append(("warn", "API image provenance is " + provenance["state"] +
                           ". Running code may differ from this checkout. Inspect the image before scheduling a restart."))
    auth = bp.auth_ready()
    for component, name, port in (("auth", "Auth Emulator", 9099), ("admin", "Admin", 3001)):
        records = [l for l in leases if l["component"] == component]
        live = [l for l in records if l["verified"]]
        stale = bool(records) and not live and all(_pid_exited(l["record"]) for l in records)
        if len(live) > 1:
            state, owner, access = "Conflict", "Conflict", "Preserve"
            issues.append(("bad", f"Multiple verified {name} controllers exist. Preserve them."))
        elif component == "auth" and auth and not live:
            state, owner, access = "Responding", "Stale record" if stale else "Unverified" if records else "Unmanaged", "Preserve"
            if records:
                issues.append(("warn", "Auth endpoints respond. Its controller record is " +
                               ("stale." if stale else "unverified.") + " Compatibility remains a launch-time check."))
        elif len(records) != len(live) or any(l["state"] == "stopping" for l in live):
            state, owner, access = ("Stale record", "Exited", "Preserve") if stale else ("Unknown", "Unknown", "Preserve")
        elif component == "auth":
            port_state = bp._port_state(port) if not auth else "busy"
            state = "Responding" if auth else "Unknown" if live or port_state != "free" else "Stopped"
            owner = ("This hub" if live[0]["here"] else "Other hub") if live else "Unknown" if auth else "—"
            access = ("Owned here" if live and live[0]["here"] else "Other hub" if live else "Preserve") if auth else "Preserve" if live else "—"
        else:
            state = "Launcher live" if live else "No lease" if bp._port_state(port) == "free" else "Unknown"
            owner = ("This hub" if live[0]["here"] else "Other hub") if live else "—"
            access = ("Owned here" if live[0]["here"] else "Other hub") if live else "—"
        resources.append(dict(name=name, state=state, owner=owner, access=access, port=str(port)))

    simulator_states = None
    if any(d.get("state") == "live" for d in devices):
        from importlib import import_module
        resources_module = import_module(".bp_resources", __package__) if __package__ else import_module("bp_resources")
        simulator_states = resources_module.simulator_states()
    for actor, label, port in (("frank", "Frank iOS", "8081"), ("codex", "Codex iOS", "8082")):
        rows = [d for d in devices if d.get("owner") == actor]
        live = [d for d in rows if d.get("state") == "live" and simulator_states is not None
                and simulator_states.get(str(d.get("device", "")).upper()) == "Booted"
                and bp._port_state(int(port)) == "busy"]
        component = "franksim" if actor == "frank" else "mobile"
        candidates = [l for l in leases if l["component"] == component and
                      (actor == "frank" or l["identity"].get("simulator_owner") == "codex")]
        if len([l for l in candidates if l["verified"]]) > 1 or (live and any(
                not l["verified"] for l in candidates)):
            resources.append(dict(name=label, state="Conflict" if len(candidates) > 1 else "Unknown",
                                  owner="Unknown", access="Preserve", port=port))
            issues.append(("warn", f"{label} has conflicting or unverified controllers. Preserve sessions."))
            continue
        here = any(l["here"] and l["verified"] and l["state"] not in ("stopping", "stopped") and any(
            d.get("device") == l["identity"].get("simulator_udid") and
            d.get("checkout") == l["identity"].get("root") for d in live) for l in candidates)
        elsewhere = any(not l["here"] and l["verified"] and l["state"] not in ("stopping", "stopped") and any(
            d.get("device") == l["identity"].get("simulator_udid") and
            d.get("checkout") == l["identity"].get("root") for d in live) for l in candidates)
        stale = bool(candidates) and all(_pid_exited(l["record"]) for l in candidates)
        state = ("Live lease" if live and (here or elsewhere) else "Stale record" if stale else
                 "Unknown" if rows or candidates or any(d.get("state") == "unknown" for d in devices)
                 else "No lease")
        access = "Owned here" if here else "Other hub" if elsewhere else "Preserve" if rows or candidates else "—"
        resources.append(dict(name=label, state=state, owner=actor.title() if rows else "—", access=access, port=port))
        if (rows or candidates) and not (here or elsewhere):
            issues.append(("warn", f"{label}: device or controller ownership is unverified."))
    for lease in leases:
        if lease["invalid"] or (lease["component"] != "shared" and not lease["verified"]):
            from importlib import import_module
            fix = import_module(".bp_fix", __package__) if __package__ else import_module("bp_fix")
            command = fix.owner_command(lease, "./bp fix inspect " + lease["component"])
            if _pid_exited(lease["record"]):
                issues.append(("warn", f"{lease['component']} controller has exited. Inspect with {command}."))
            else:
                issues.append(("warn", f"{lease['component']} has an unverified controller record. Inspect with {command}."))
    if any(d.get("state") == "unknown" for d in devices):
        issues.append(("warn", "An iOS ownership record could not be verified."))
    if any(d.get("owner") not in ("frank", "codex", None) for d in devices):
        issues.append(("warn", "A legacy iOS owner is recorded; inspect before changing sessions."))

    borrowers = []
    try:
        directory = bp.IOS_OWNERS
        if directory.exists() and not directory.is_symlink():
            stat = directory.stat()
            if stat.st_uid == os.getuid() and not stat.st_mode & 0o077:
                for path in directory.glob("shared-borrow-*.json"):
                    record = _read_record(path)
                    if record and record.get("purpose") == "franksim" and bp._pid_exists(record.get("pid")):
                        borrowers.append("Frank launch")
                    else:
                        issues.append(("warn", "An unverified shared-service reservation exists."))
    except OSError:
        issues.append(("warn", "Shared-service reservations could not be inspected."))

    for resource in resources:
        resource["port_state"] = bp._port_state(int(resource["port"]))
        resource["reserved_by"] = (", ".join(sorted(set(borrowers))) or "—") if resource["name"] in (
            "PostgreSQL", "Backend API") else "—"
    branches = []
    checkouts = [(name, root, name) for name, root in roots.items()]
    checkouts.append(("frank release", bp.frank_checkout(roots), "mobile"))
    seen = {str(root.resolve()) for _, root, _ in checkouts}
    for _, hub in _hub_dirs(bp):
        if str(hub.resolve()) not in seen:
            checkouts.append(("hub: " + hub.name, hub, "hub"))
            seen.add(str(hub.resolve()))
    for lease in leases:
        root = Path(lease["identity"].get("root") or "/")
        project = {"shared": "server", "auth": "mobile", "mobile": "mobile",
                   "franksim": "mobile", "admin": "admin"}[lease["component"]]
        if root != Path("/") and str(root.resolve()) not in seen and root.is_dir():
            checkouts.append((project + ": " + root.name, root, project))
            seen.add(str(root.resolve()))
    for name, root, project in checkouts:
        info = bp.startup.inspect(project, root, True, None)
        sessions = sorted({("Frank" if l["component"] == "franksim" else
                            "Codex" if l["identity"].get("simulator_owner") == "codex" else
                            "This hub" if l["here"] else "Other hub")
                 for l in leases if (l["identity"].get("root") == str(root.resolve()) or
                                     l["hub"] == str(root.resolve())) and l["verified"]})
        source = ""
        if info.get("branch") == "detached" and project == "mobile":
            state, head = bp.probe(root, "git", "--no-optional-locks", "rev-parse", "--verify",
                                   "refs/remotes/origin/release/2.0")
            if state == "ok" and head == info.get("head"):
                source = "matches local origin/release/2.0"
        branches.append(dict(name=name, root=str(root), branch=info.get("branch", "unknown"),
                             head=info.get("head", "")[:8], checkout=info.get("checkout", "unknown"),
                             dirty=info.get("dirty"), sessions=", ".join(sessions) or "—", source=source))
    if any(b["name"] == "hub" and b["dirty"] for b in branches):
        issues.append(("warn", "Hub checkout has uncommitted changes."))
    return dict(resources=resources, leases=leases, branches=branches, issues=issues, shared_evidence=shared_evidence,
                cli_version=checkout_version(bp),
                borrowers=sorted(set(borrowers)), provenance=provenance)


def checkout_version(bp):
    """Compare local refs only. Fetching is an explicit user operation."""
    try:
        def git(*args):
            result = subprocess.run(["git", "--no-optional-locks", *args], cwd=bp.HUB,
                       capture_output=True, text=True, timeout=3, check=False)
            return result.stdout.strip() if result.returncode == 0 else None
        head = git("rev-parse", "HEAD")
        upstream = git("rev-parse", "--verify", "refs/remotes/origin/main")
        behind = git("rev-list", "--count", "HEAD..refs/remotes/origin/main") if head and upstream else None
        return dict(head=head, origin_main=upstream, behind=behind)
    except (OSError, subprocess.SubprocessError):
        return dict(head=None, origin_main=None, behind=None)


def _tone_state(state):
    return {"Running": "good", "Ready": "good", "Live lease": "good", "Stopped": "muted",
            "No lease": "muted", "Unhealthy": "bad", "Conflict": "bad"}.get(state, "warn")


def _shared_commands(report):
    """Describe prerequisites only. Shutdown still performs its own checks."""
    shared = [r for r in report["resources"] if r["name"] in ("PostgreSQL", "Backend API")]
    reusable = any(s.get("reusable") and s.get("default") for s in report.get("shared_evidence", []))
    if any(r["state"] in ("Conflict", "Unhealthy") for r in shared):
        launch = "Blocked"
    elif reusable and not any(l["here"] and l["component"] == "shared" for l in report["leases"]):
        launch = "Conditional"
    elif any(r["state"] == "Unknown" or r["access"] == "Preserve" for r in shared):
        launch = "Unknown"
    else:
        launch = "Conditional"
    local = [l for l in report["leases"] if l["here"] and l["component"] == "shared"]
    borrowers = report["borrowers"] or any(l["here"] and l["component"] in
                  ("auth", "mobile", "admin", "franksim") for l in report["leases"])
    if any(r["state"] == "Conflict" for r in shared):
        stop = "Blocked"
    elif any(r["state"] == "Unknown" for r in shared):
        stop = "Unknown"
    elif borrowers:
        stop = "Blocked"
    elif len(local) == 1 and local[0]["shutdown_candidate"]:
        stop = "Conditional"
    elif any(r["access"] in ("Borrowable", "Preserve") for r in shared):
        stop = "Blocked"
    elif local:
        stop = "Blocked"
    else:
        stop = "No session"
    return launch, stop


def _session_launch(report):
    shared, _ = _shared_commands(report)
    auth = next(r for r in report["resources"] if r["name"] == "Auth Emulator")
    if shared == "Blocked" or auth["state"] == "Conflict":
        return "Blocked"
    if shared == "Unknown" or auth["access"] == "Preserve":
        return "Unknown"
    return "Conditional"



def actions(report):
    """Explain observed state separately from the launcher's final checks."""
    r = {item["name"]: item for item in report["resources"]}
    shared, stop = _shared_commands(report)
    auth = r["Auth Emulator"]
    def session(name):
        item = r[name]
        if item["state"] == "Live lease" and item["access"] in ("Owned here", "Other hub"):
            return "Already running", "Verified session; launcher rechecks release on invocation"
        if item["access"] == "Preserve" or item["state"] in ("Conflict", "Stale lease"):
            return "Check at launch", "Inspect the device/controller record first"
        readiness = _session_launch(report)
        if readiness == "Blocked":
            return "Blocked", "Shared services or Auth have a conflict"
        return "Check at launch", ("Local prerequisites ready; device and release checked at launch"
                                   if readiness == "Conditional" else "Dependency evidence needs inspection")
    def shutdown(name):
        item = r[name]
        if item["access"] == "Owned here":
            return "Eligible", "Verified controller here; shutdown rechecks ownership"
        if item["access"] == "Other hub":
            return "Blocked", "Run from the owning hub"
        if item["state"] == "No lease" and item["access"] == "—":
            return "No session", "No device lease found"
        return "Blocked", "Controller ownership needs inspection"
    frank, frank_why = session("Frank iOS")
    mobile, mobile_why = session("Codex iOS")
    fs, fs_why = shutdown("Frank iOS")
    ms, ms_why = shutdown("Codex iOS")
    reuse = all(r[n]["state"] == "Running" and r[n]["access"] in ("Owned here", "Borrowable")
                for n in ("PostgreSQL", "Backend API"))
    if any(s.get("reusable") and s.get("default") for s in report.get("shared_evidence", [])) and not any(
            l["here"] and l["component"] == "shared" for l in report["leases"]):
        reuse = True
    if any(l["here"] and l["component"] == "shared" and not l["shutdown_candidate"]
           for l in report["leases"]):
        reuse = False
    return [
        ("./bp status", "Available", "Read-only workspace view"),
        ("./bp franksim status", "Available", "Read-only Frank view"),
        ("./bp franksim", frank, frank_why),
        ("./bp franksim stop", fs, fs_why),
        ("./bp up shared", "Reuse" if reuse else "Blocked" if shared == "Blocked" else "Check at launch",
         "Compatible stack observed" if reuse else "Checks Compose identity and ports"),
        ("./bp down --owned shared", "Eligible" if stop == "Conditional" else stop,
         "Rechecks ownership and borrowers" if stop == "Conditional" else "Ownership or borrowers prevent shutdown"
         if stop == "Blocked" else "Inspect shared ownership" if stop == "Unknown" else "No local owned stack"),
        ("./bp up auth", "Check at launch" if auth["state"] == "Responding" else
         "Blocked" if auth["state"] == "Conflict" else "Check at launch",
         "Endpoints respond; emulator compatibility is unverified" if auth["state"] == "Responding" else "Checks Auth identity"),
        ("./bp up mobile", mobile, mobile_why),
        ("./bp down --owned mobile", ms, ms_why),
        ("./bp fix", "Available", "Read-only diagnostics and recommendations"),
    ]

def issue_action(message):
    """Explain the consequence and the next safe action for a workspace warning."""
    if "Docker" in message or "configuration hash" in message:
        return "Shared service identity is uncertain. Run ./bp fix inspect shared; preserve containers."
    if "controller has exited" in message or "unverified controller record" in message:
        return "A record alone cannot prove a live session. Run ./bp fix reset --plan."
    if "iOS" in message or "simulator" in message:
        return "Device ownership is uncertain. Preserve sessions and run ./bp fix inspect franksim."
    if "provenance" in message or "revision" in message:
        return "Running code may differ from the checkout. Coordinate any rebuild with the owner."
    if "unmanaged ownership" in message:
        return "Shutdown ownership is unavailable. Run ./bp fix inspect shared before changing services."
    if "uncommitted changes" in message:
        return "Local edits are present. Preserve them before switching or updating the checkout."
    return "Ownership may be uncertain. Run ./bp fix for the next safe action."


def render(report, color=False, section=None):
    def heading(s):
        return paint(s, "info", color)
    lines = [heading("BeerPassport workspace")]
    version = report.get("cli_version")
    if version:
        head = (version.get("head") or "unknown")[:8]
        behind = version.get("behind")
        lines.append(f"CLI checkout: {head} · " +
                     (f"{behind} commit(s) behind local origin/main" if behind and behind != "0" else
                      "matches or includes local origin/main" if behind == "0" else "upstream unknown"))
        lines.append("Remote freshness unchecked. Fetch origin explicitly to refresh the comparison.")
    if report["issues"]:
        lines += [heading("Issues")]
        for t, message in sorted(report["issues"], key=lambda item: item[0] != "bad"):
            lines.append(paint(("! " if t == "warn" else "× ") + message, t, color))
            lines.append("  " + issue_action(message))
        lines.append("")
    if section != "branches" and section != "owners":
        rows = []
        for r in report["resources"]:
            access = r["access"]
            rows.append([(r["name"], "info"), (r["state"], _tone_state(r["state"])),
                         (r["owner"], "info"), (access, "borrow" if access == "Borrowable" else
                          "good" if access == "Owned here" else "warn" if access == "Preserve" else "muted"),
                         (r.get("reserved_by", "—"), "borrow"),
                         (r["port"] + " " + r.get("port_state", "unknown"), "muted")])
        lines += ["", heading("Services & simulators"), table(["Resource", "Service health", "Current controller", "Can stop from this hub", "In use by", "Port availability"], rows, color),
                  "Shared reservations: " + (", ".join(report["borrowers"]) or "none verified")]
        for shared in report.get("shared_evidence", []):
            for container in shared.get("containers") or []:
                if container.get("config_identity") == "recognized-legacy-postgres":
                    lines.append("  PostgreSQL uses a legacy Compose file. Its effective configuration hash, "
                                 "port and volume match the local definition. Use ./bp fix inspect shared.")
        lines.append("Port numbers identify endpoints. A responding port alone does not verify service ownership.")
        lines += [heading("Session details")]
        for lease in report["leases"]:
            identity = lease.get("identity") or {}
            started_by = identity.get("simulator_owner") or ("Frank" if lease["component"] == "franksim" else "Hub")
            controller = ("This hub" if lease["here"] else "Other hub") if lease["verified"] else "Unverified"
            lines += [f"  {lease['component']} · Started by {started_by} · Started from {lease['hub']}",
                      f"    Current controller: {controller} · In use by: " +
                      (", ".join(report["borrowers"]) if lease["component"] == "shared" and report["borrowers"] else "no verified borrowers")]
        p = report.get("provenance")
        if p:
            lines += [heading("Image provenance"), f"  State: {p['state']}",
                      f"  Image ID: {p.get('image_id') or 'unknown'}",
                      f"  Created: {p.get('created') or 'unknown'}",
                      f"  Git SHA: {p.get('sha') or 'untracked'}",
                      f"  Dirty: {p.get('dirty', 'unknown')} · Fingerprint: {p.get('fingerprint') or 'unknown'}"]
    if section != "owners":
        rows = [[(b["name"], "info"), (b["branch"] if section == "branches" or len(b["branch"]) <= 32 else b["branch"][:29] + "...", "warn" if b["dirty"] else "good" if b["checkout"] == "ok" else "warn"),
                 (b["head"] or "—", "muted"), ("Modified" if b["dirty"] else "Clean" if b["dirty"] is False else b["checkout"], "warn" if b["dirty"] else "muted"),
                 (b["sessions"], "info")] for b in report["branches"]]
        lines += ["", heading("Branches & checkouts"), table(["Checkout", "Branch / HEAD", "Commit", "Tree", "Session"], rows, color),
                  "Git branches have no inherent owner. Session labels come from verified controllers."]
        if section == "branches":
            lines += [f"  {b['name']}: {b['root']}" + (f" · {b['source']}" if b.get("source") else "")
                      for b in report["branches"]]
    if section == "owners":
        rows = [[(l["component"], "info"), ("This hub" if l["here"] else "Other hub", "info"),
                 (("Containers verified live" if l["component"] == "shared" else "Controller verified") if l["verified"] else
                  f"Containers match / {l['container_state']}" if l["container_match"] else "Recorded / unverified", "good" if l["verified"] else "warn"),
                 (l["hub"], "muted")] for l in report["leases"]]
        lines += ["", heading("Lease records"), table(["Resource", "Hub", "Evidence", "Hub checkout"], rows, color),
                  "Run ./bp status to see live service evidence.",
                  "Run ./bp fix for commands in each record's owning checkout.",
                  "Shared reservations: " + (", ".join(report["borrowers"]) or "none verified")]
    if section is None:
        rows = [[(cmd, "info"), (result, "good" if result in ("Available", "Already running") else
                 "borrow" if result == "Reuse" else "bad" if result == "Blocked" else "warn"),
                 (why, "muted")] for cmd, result, why in actions(report)]
        lines += ["", heading("Commands from this hub"), table(["Command", "Result", "Why"], rows, color),
                  "Commands recheck ownership and prerequisites when run."]
    if report["issues"]:
        lines.append("Impact: affected services may be unsafe to reuse or stop.")
        if any(t == "bad" for t, _ in report["issues"]):
            lines.append("Next: inspect conflicting controllers or projects with ./bp status --owners. Preserve resources.")
        else:
            lines.append("Next: inspect ./bp status --owners and ./bp franksim status before changing services.")
    elif section is None:
        lines += ["", "No issues detected by local checks. App sign-in and remote branches are unchecked."]
    return "\n".join(lines)


def frank_render(report, color=False):
    def heading(s):
        return paint(s, "info", color)
    names = ("PostgreSQL", "Backend API", "Auth Emulator", "Frank iOS")
    rows = [[(r["name"], "info"), (r["state"], _tone_state(r["state"])),
             (r["owner"], "info"), (r["access"], "borrow" if r["access"] == "Borrowable" else "muted")]
            for r in report["resources"] if r["name"] in names]
    branch = next(b for b in report["branches"] if b["name"] == "frank release")
    sessions = [l for l in report["leases"] if l["component"] == "franksim"]
    session = sessions[0] if len(sessions) == 1 else None
    device = next(r for r in report["resources"] if r["name"] == "Frank iOS")
    action_map = {cmd: (result, why) for cmd, result, why in actions(report)}
    launch, launch_why = action_map["./bp franksim"]
    stop, stop_why = action_map["./bp franksim stop"]
    identity = session["identity"] if session else {}
    controller = (("This hub" if session["here"] else "Other hub") if session and session["verified"] else
                  "Exited" if session and _pid_exited(session["record"]) else "Unverified")
    lines = [heading("Frank simulator"), "", heading("Session & dependencies"),
             table(["Resource", "State", "Owner", "This hub"], rows, color),
             f"Controller: {controller}",
             f"Recorded state: {session['state'] if session else 'none'}",
             "A recorded running state does not establish a live simulator session.",
             f"Device: {identity.get('model', 'unknown')} · Metro: {identity.get('metro_port', 'unknown')}",
             f"Mode: {identity.get('mode', 'unknown')}" +
             (f" · Account: {identity['account']}" if identity.get("account") else ""), "",
             heading("Release checkout"), f"Path: {branch['root']}",
             f"Git: {branch['branch']} @ {branch['head'] or 'unknown'} · {branch['checkout']}",
             "App health and sign-in: not verified", "",
             "Commands", "  ./bp franksim status   Available",
             f"  ./bp franksim          {launch} · {launch_why}",
             f"  ./bp franksim stop     {stop} · {stop_why}",
             "  ./bp fix inspect auth  Inspect Auth evidence"]
    if session:
        lines.insert(2, f"Controller checkout: {session['hub']}")
    if report["issues"]:
        lines += ["", heading("Workspace issues")] + [paint("! " + msg, tone, color) for tone, msg in report["issues"]]
    return "\n".join(lines)
