"""Thin, repository-local BeerPassport command dispatcher."""
import os
from pathlib import Path
import subprocess
import sys
if __package__:
    from scripts.startup import PROJECTS, is_expected_origin, probe
else:  # direct execution of scripts/test_bp_cli.py
    from startup import PROJECTS, is_expected_origin, probe

HUB = Path(__file__).resolve().parents[1]
DEFAULTS = {
    "hub": HUB,
    "mobile": HUB.parents[1] / "Frontend" / "beer-passport",
    "server": HUB.parents[1] / "Backend" / "beer-passport-server",
    "admin": HUB.parents[1] / "Admin" / "beer-passport-admin",
}
ENV_KEYS = {name: f"BP_{name.upper()}_ROOT" for name in DEFAULTS}


def roots_from_env(env=None):
    env = os.environ if env is None else env
    return {name: Path(env.get(ENV_KEYS[name], path)).expanduser().resolve()
            for name, path in DEFAULTS.items()}


def execute(argv, cwd):
    try:
        return subprocess.run(argv, cwd=cwd, check=False).returncode
    except FileNotFoundError:
        print(f"bp: required command unavailable: {argv[0]}", file=sys.stderr)
        return 127
    except OSError as error:
        print(f"bp: cannot run {argv[0]} in {cwd}: {error}", file=sys.stderr)
        return 126


def run_repo(roots, repo, args):
    root = roots[repo]
    if not root.is_dir():
        print(f"bp: {repo} checkout not found: {root} (set {ENV_KEYS[repo]})", file=sys.stderr)
        return 2
    state, origin = probe(
        root, "git", "--no-optional-locks", "remote", "get-url", "origin"
    )
    if state != "ok":
        print(
            f"bp: cannot verify {repo} checkout at {root}: local Git origin is unavailable; "
            f"set {ENV_KEYS[repo]} to a Git checkout with origin configured",
            file=sys.stderr,
        )
        return 2
    expected = "FrankPizz10/" + PROJECTS[repo][1]
    if not is_expected_origin(origin, expected):
        print(
            f"bp: wrong repository at {root}: expected github.com/{expected}; "
            f"set {ENV_KEYS[repo]} to the intended checkout",
            file=sys.stderr,
        )
        return 2
    return execute(args, root)


def usage():
    print("Usage: bp status | doctor [mobile] | verify mobile [--resume] | check {mobile|server|admin} | context A4", file=sys.stderr)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    roots = roots_from_env()
    if args == ["status"]:
        return run_repo(roots, "hub", [sys.executable, str(HUB / "scripts/startup.py"), "hub", "--root", str(roots["hub"]), "--local"])
    if args == ["doctor"]:
        status = 0
        for repo in ("hub", "mobile", "server", "admin"):
            code = run_repo(roots, repo, [sys.executable, str(HUB / "scripts/startup.py"), repo, "--root", str(roots[repo]), "--local"])
            if code and not status:
                status = code
        return status
    if args == ["doctor", "mobile"]:
        return run_repo(roots, "mobile", ["npm", "run", "--silent", "ios:doctor", "--", "--json"])
    if len(args) >= 2 and args[:2] == ["verify", "mobile"]:
        extra = args[2:]
        if any(arg != "--resume" for arg in extra) or extra.count("--resume") > 1:
            usage()
            return 2
        return run_repo(roots, "mobile", ["npm", "run", "--silent", "ios:verify", "--", *extra])
    if len(args) == 2 and args[0] == "check" and args[1] in ("mobile", "server", "admin"):
        repo = args[1]
        checks = {
            "mobile": [["npm", "run", "lint"], ["npm", "run", "format:check"], ["npm", "run", "typecheck"], ["npm", "test"]],
            "server": [["npm", "run", "lint"], ["npm", "test"], ["npm", "run", "build"]],
            "admin": [["npm", "run", "lint"], ["npm", "run", "format:check"], ["npm", "test", "--", "--watchAll=false"], ["npm", "run", "build"]],
        }
        for command in checks[repo]:
            code = run_repo(roots, repo, command)
            if code:
                return code
        return 0
    if args == ["context", "A4"]:
        print(f"A4 approved API contracts brief: {roots['hub'] / 'issues/015-api-contracts.md'}")
        return 0 if (roots["hub"] / "issues/015-api-contracts.md").is_file() else 2
    usage()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
