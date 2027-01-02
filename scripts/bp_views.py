"""Read-only presentation and launch ledger summaries for the hub CLI."""
import re
from pathlib import Path


def launch_progress(root):
    """Summarize recorded ledger states without treating them as live evidence."""
    path = Path(root) / "LAUNCH_BACKLOG.md"
    rows = []
    for line in path.read_text().splitlines():
        if not line.startswith("|"):
            continue
        cells = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(cells) != 9 or not re.fullmatch(r"(?:BP-\d+|ART-\d+|[AD]\d+(?:\.\d+|[a-zA-Z])?)", cells[0]):
            continue
        ident, priority, title, _, dependencies, status, _, _, _ = cells
        label = status.upper()
        if "HISTORICAL" in label or "SUPERSEDED" in label:
            category = "historical"
        elif label == "DONE" or label.startswith("DONE "):
            category = "recorded_done"
        elif label == "MERGED" or label.startswith("MERGED "):
            category = "recorded_merged"
        elif label.startswith(("READY", "IN_PROGRESS", "IN_REVIEW", "IN PROGRESS", "IN REVIEW", "BLOCKED", "VERIFY", "PROPOSED", "DEFERRED", "TRACK THROUGH")):
            category = "open"
        else:
            category = "unknown"
        rows.append(dict(id=ident, priority=priority, title=title, dependencies=dependencies,
                         status=status, category=category))
    if not rows:
        raise ValueError("no task rows found in LAUNCH_BACKLOG.md")
    counts = {key: sum(row["category"] == key for row in rows) for key in
              ("recorded_done", "recorded_merged", "open", "historical", "unknown")}
    next_action = None
    status_path = Path(root) / "LAUNCH_STATUS.md"
    if status_path.is_file():
        match = re.search(r"^## Next recommended action\s*\n(.*?)(?=^## |\Z)",
                          status_path.read_text(), re.M | re.S)
        if match:
            next_action = " ".join(match[1].strip().split()) or None
    return dict(schema_version=1, source="LAUNCH_BACKLOG.md", evidence="recorded only",
                counts=counts, next_action=next_action, tasks=rows)


def launch_text(report):
    counts = report["counts"]
    lines = ["Launch progress · recorded in the backlog",
             f"  Done {counts['recorded_done']}  ·  Merged {counts['recorded_merged']}  ·  Open {counts['open']}",
             f"  Historical {counts['historical']}  ·  Unknown {counts['unknown']}",
             "  Merge and completion records do not verify deployment or release."]
    action = report["next_action"]
    if action:
        action = re.split(r"(?<=\.)\s+(?=[A-Z])", action.replace("**", ""), maxsplit=1)[0]
    lines.append("Next (recorded): " + (action or "Review LAUNCH_STATUS.md and the backlog."))
    return "\n".join(lines)


def frank_text(lease, devices):
    valid = bool(lease) and not lease.get("_invalid")
    identity = (lease or {}).get("identity") or {}
    if not isinstance(identity, dict):
        identity = {}
    device = identity.get("simulator_udid")
    matching = [r for r in devices if device and r.get("device") == device and r.get("owner") == "frank"]
    lines = ["Frank simulator"]
    if valid:
        detail = " · ".join(str(identity[k])[:8] if k == "revision" else str(identity[k])
                            for k in ("model", "mode", "revision") if identity.get(k))
        if detail:
            lines.append(f"  Recorded session: {detail}")
    if matching and matching[0].get("state") == "live":
        lines += [f"  Device lease: verified process identity ({device})",
                  "  Session health and sign-in: unknown",
                  "Next: inspect the session, or use ./bp franksim stop from its owning hub."]
    elif lease and not valid:
        lines += ["  Hub lease: unknown (unreadable)", "Next: inspect the ownership record; preserve resources."]
    elif valid or devices:
        state = matching[0].get("state") if matching else "unknown"
        lines += [f"  Hub lease: {'recorded' if valid else 'none recorded'} · device: {state or 'unknown'}",
                  "Next: inspect the owning worktree and device lease before launching or stopping."]
    else:
        lines += ["  Hub lease: none recorded", "  Live session: unknown",
                  "Next: run ./bp status for local readiness, then ./bp franksim to launch."]
    return "\n".join(lines)


HELP = {
    "worktree": ("Manage guarded agent worktrees.",
                 "./bp worktree doctor hub | ./bp worktree preflight hub --name task --branch feat/task --base HEAD --owner agent",
                 "Uses the configured Safe Git policy. Creation requires a clean source checkout."),
    "fix": ("Inspect local issues and recommended repairs.",
            "./bp fix | ./bp fix reset --plan | ./bp fix repair auth --plan",
            "Use ./bp --owner-hub <checkout> fix inspect auth to inspect a peer record. Plans are read-only. Apply requires interactive approval."),
    "status": ("Inspect the hub and local launch readiness.",
               "./bp status | ./bp status --branches | ./bp status --owners | ./bp status --json",
               "Read-only local checks. No fetch, startup or shutdown. Redirected output retains legacy JSON lines."),
    "franksim": ("Launch or inspect Frank's release simulator.",
                 "./bp franksim 18p login | ./bp franksim status | ./bp franksim stop",
                 "Launch may fetch, advance the dedicated clean worktree, install/build and start local services. Stop rechecks ownership."),
    "launch": ("Summarize recorded launch backlog progress.",
               "./bp launch status | ./bp launch status --json",
               "Read-only Markdown ledger summary. Records do not establish deployment or current verification."),
    "doctor": ("Inspect checkout or mobile simulator diagnostics.",
               "./bp doctor | ./bp doctor mobile",
               "Hub checks are local and read-only. Mobile runs the mobile repository's iOS doctor."),
    "services": ("Check local service ports.",
                 "./bp services",
                 "Read-only TCP probes. A listener does not establish identity or health."),
    "runtime": ("Find the pinned local Node runtime.",
                "./bp runtime mobile",
                "Read-only discovery. Nothing is installed."),
    "exec": ("Run a command in a validated checkout with its pinned runtime.",
             "./bp exec mobile -- npm run typecheck",
             "Runs the supplied command with its full side effects. The PATH change is child-only."),
    "up": ("Start owned local development services.",
           "./bp up shared | ./bp up mobile --synthetic-auth | ./bp up admin",
           "May start containers, migrate/seed local data or build/boot a simulator. Compatible services may be borrowed."),
    "down": ("Stop services owned by this hub worktree.",
             "./bp down --owned admin | ./bp down --force shared --plan",
             "Rechecks ownership and active borrowers. Preserves borrowed or uncertain resources and volumes."),
    "check": ("Run repository quality checks.",
              "./bp check mobile | ./bp check server | ./bp check admin",
              "Runs repository scripts, including tests and builds. Stops at the first failure."),
    "verify": ("Run mobile native verification.",
               "./bp verify mobile --resume",
               "Runs the mobile verifier, which may use simulators and local services."),
    "context": ("Locate an approved implementation brief.",
                "./bp context A4",
                "Read-only path lookup."),
    "guide": ("Browse common commands in a terminal.",
              "./bp guide",
              "Interactive help only. No commands are executed."),
}


SYNTAX = {
    "worktree": "bp worktree {preflight|create|list|doctor|recover|cleanup} {hub|mobile|server|admin} [options]",
    "fix": "bp fix [inspect <component> | repair <component> --plan | repair auth --apply <plan-id> | resume auth --plan|--apply <plan-id> | archive <component> --plan|--apply <plan-id>]",
    "status": "bp status [--human|--json]",
    "franksim": "bp franksim [18|18p|18pm|17e] [login] | bp franksim status [--human|--json] | bp franksim stop",
    "launch": "bp launch status [--json]",
    "doctor": "bp doctor [mobile]",
    "services": "bp services",
    "runtime": "bp runtime {mobile|server|admin}",
    "exec": "bp exec {mobile|server|admin} -- <command> [args...]",
    "up": "bp up {shared|auth|mobile|admin} (mobile also accepts --synthetic-auth)",
    "down": "bp down --owned [shared|auth|mobile|admin|all] | bp down --force shared --plan | bp down --force shared --execute <plan-id>",
    "check": "bp check {mobile|server|admin}",
    "verify": "bp verify mobile [--resume]",
    "context": "bp context A4",
    "guide": "bp guide",
}


def color_help(text, enabled=False):
    if not enabled:
        return text
    headings = {"Start here", "Simulators and services", "Checks and tools", "Project and help",
                "Quick commands", "Choose a device", "Sign-in", "Examples:", "Effects:"}
    return "\n".join(f"\033[1m{line}\033[0m" if line in headings else line for line in text.split("\n"))


def help_text(command=None):
    if command == "franksim":
        return "\n".join([
            "Frank simulator · local release inspection",
            "",
            "Quick commands",
            "  ./bp franksim              Launch the default iPhone 18 Pro Max",
            "  ./bp franksim status       Inspect session and dependencies",
            "  ./bp franksim stop         Stop this hub's owned Frank session",
            "",
            "Choose a device",
            "  18pm   iPhone 18 Pro Max (default)",
            "  18p    iPhone 18 Pro",
            "  18     iPhone 18",
            "  17e    iPhone 17e",
            "",
            "Sign-in",
            "  Default   Riley synthetic sign-in",
            "  login     Normal login and registration",
            "",
            "Examples:",
            "  ./bp franksim 18p",
            "  ./bp franksim 18p login",
            "  ./bp franksim 17e login",
            "  ./bp franksim status --json",
            "",
            "Effects:",
            "  Launch may fetch and advance the dedicated clean release checkout,",
            "  install dependencies, build and start local services.",
            "  Compatible shared services may be borrowed. Stop rechecks ownership",
            "  and preserves borrowed services.",
            "  Run ./bp status for the full workspace.",
        ])
    if command == "status":
        return "\n".join([
            "Workspace status",
            "  ./bp status                Services, owners, branches and commands",
            "  ./bp status --branches     Full checkout paths and branch details",
            "  ./bp status --owners       Lease records and controller evidence",
            "  ./bp status --human        Readable output (default)",
            "  ./bp status --json         Versioned machine-readable output",
            "",
            "Examples:",
            "  ./bp status --owners",
            "",
            "Effects:",
            "  Local read-only checks. No fetch, startup or shutdown.",
            "  Use --json for a JSON object or --jsonl for legacy JSON lines.",
        ])
    if command:
        title, example, effects = HELP[command]
        return f"{title}\nUsage: {SYNTAX[command]}\nExamples: {example}\nEffects: {effects}\nSee docs/cli.md for syntax and safeguards."
    return "\n".join([
        "BeerPassport hub CLI",
        "Usage: ./bp <command> [options]",
        "  status       Local workspace and readiness",
        "  franksim     Frank's simulator lifecycle",
        "  launch       Recorded launch progress",
        "  doctor       Checkout or mobile diagnostics",
        "  fix          Inspect issues and recommended repairs",
        "  services     Local port probes",
        "  up / down    Start or stop owned local services",
        "  check        Repository quality checks",
        "  verify       Native mobile verification",
        "  runtime      Find pinned Node",
        "  exec         Run in a repository",
        "  context      Locate an implementation brief",
        "  guide        Interactive help in a terminal",
        "",
        "Start with ./bp status, then ./bp franksim when ready.",
        "Use ./bp <command> --help for examples and effects.",
        "Use --json with status, franksim status or launch status for scripts.",
    ])


def guide(input_stream, output_stream):
    """Display help only. Never dispatch a command from interactive input."""
    print("BeerPassport guide", file=output_stream)
    keys = list(HELP)
    for index, key in enumerate(keys, 1):
        print(f"  {index:2}. {key} — {HELP[key][0]}", file=output_stream)
    print("Choose a number for help, or press Enter to exit: ", end="", file=output_stream, flush=True)
    choice = input_stream.readline().strip()
    if not choice:
        return 0
    if not choice.isdigit() or not 1 <= int(choice) <= len(keys):
        print("Invalid choice.", file=output_stream)
        return 2
    print(help_text(keys[int(choice) - 1]), file=output_stream)
    return 0
