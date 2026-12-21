"""Read-only BeerPassport checkout and GitHub inventory. No fetch or repair."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

HUB = Path(__file__).resolve().parents[1]
PROJECTS = {
    "hub": ("ProjectHub", "beer-passport-project", "main"),
    "mobile": ("Frontend", "beer-passport", "release/2.0"),
    "server": ("Backend", "beer-passport-server", "release/2.0"),
    "admin": ("Admin", "beer-passport-admin", "master"),
}


def probe(root, *args):
    try:
        result = subprocess.run(
            args, cwd=root, capture_output=True, text=True, errors="replace",
            timeout=12, env={**os.environ, "GIT_TERMINAL_PROMPT": "0",
                            "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"},
        )
    except subprocess.TimeoutExpired:
        return "timeout", ""
    except FileNotFoundError:
        return "missing_tool", ""
    except OSError:
        return "denied", ""
    if result.returncode == 0:
        return "ok", result.stdout.strip()
    error = result.stderr.lower()
    for state, markers in (
        ("dns", ("could not resolve", "no such host", "name resolution")),
        ("denied", ("operation not permitted", "permission denied")),
        ("auth", ("authentication failed", "gh auth login", "http 401")),
        ("network", ("error connecting", "failed to connect")),
    ):
        if any(marker in error for marker in markers):
            return state, ""
    return "unknown", ""


def is_expected_origin(origin, repo):
    """Return whether origin identifies exactly the expected GitHub repository."""
    expected = repo.removesuffix(".git").strip("/").casefold()
    if not expected or expected.count("/") != 1:
        return False

    # Git's common SCP-like SSH spelling is not a URL, so parse it separately.
    if origin.startswith("git@github.com:"):
        path = origin[len("git@github.com:"):].removesuffix(".git").strip("/")
        return path.casefold() == expected

    try:
        parsed = urlsplit(origin)
        path = parsed.path.removeprefix("/").removesuffix(".git").strip("/").casefold()
        if parsed.scheme == "https":
            return (parsed.hostname == "github.com" and parsed.port in (None, 443)
                    and parsed.username is None and parsed.password is None
                    and not parsed.query and not parsed.fragment and path == expected)
        if parsed.scheme == "ssh":
            return (parsed.hostname == "github.com" and parsed.username == "git"
                    and not parsed.query and not parsed.fragment and path == expected)
    except ValueError:
        return False
    return False


def inspect(project, root, local, feature):
    _, name, base = PROJECTS[project]
    repo = "FrankPizz10/" + name
    report = {"project": project, "base": base, "root": str(root)}
    if not root.is_dir():
        return dict(report, checkout="missing", next="Supply --root for this checkout.")
    for field, command in (
        ("root", ["rev-parse", "--show-toplevel"]),
        ("origin", ["remote", "get-url", "origin"]),
        ("head", ["rev-parse", "--verify", "HEAD"]),
        ("branch", ["branch", "--show-current"]),
        ("dirty", ["status", "--porcelain"]),
        ("branches", ["for-each-ref", "--format=%(refname:short)", "refs/heads/"]),
    ):
        state, value = probe(root, "git", "--no-optional-locks", *command)
        if state != "ok":
            return dict(report, checkout=state, step=field, next="Inspect local Git access.")
        if field == "root" and Path(value).resolve() != root:
            return dict(report, checkout="wrong_root")
        if field == "origin":
            if not is_expected_origin(value, repo):
                return dict(report, checkout="unverified_origin")
        elif field == "branches":
            if feature:
                report["featureExistsLocally"] = feature in value.splitlines()
        elif field == "dirty":
            report[field] = bool(value)
        else:
            report[field] = value or "detached"
    report.update(checkout="ok", remote="unchecked", prs="unchecked")
    if local:
        return report
    ref = "refs/heads/" + base
    state, line = probe(root, "git", "ls-remote", "origin", ref)
    if state == "ok":
        match = re.fullmatch(r"([0-9a-f]{40})\s+" + re.escape(ref), line)
        if match:
            report["remoteHead"] = match[1]
            state = "matches" if match[1] == report["head"] else "differs"
        else:
            state = "missing_ref"
    report["remote"] = state
    for kind, limit in (("open", "20"), ("merged", "5")):
        status, numbers = probe(root, "gh", "pr", "list", "-R", repo, "--state",
                                kind, "-L", limit, "--json", "number", "--jq", ".[].number")
        if status != "ok":
            report["prs"] = status
            break
        report[kind] = [int(n) for n in numbers.split() if n.isdigit()]
    else:
        report["prs"] = "sampled"
    if state not in ("matches", "differs") or report["prs"] != "sampled":
        report["next"] = "Use GitHub connector or scoped read access. Continue independent work."
    elif state == "differs":
        report["next"] = "Check ancestry before integration. A feature branch may be ahead."
    else:
        report["next"] = "Skip fetch. Review overlap and preserve local changes."
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROJECTS)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--feature")
    parser.add_argument("--local", action="store_true")
    args = parser.parse_args()
    folder, repo_name, _ = PROJECTS[args.project]
    default = HUB if args.project == "hub" else HUB.parents[1] / folder / repo_name
    data = inspect(args.project, (args.root or default).resolve(), args.local, args.feature)
    print(json.dumps(data))
    if data["checkout"] != "ok":
        raise SystemExit(2)
    if not args.local and (data["prs"] != "sampled" or "remoteHead" not in data):
        raise SystemExit(1)
