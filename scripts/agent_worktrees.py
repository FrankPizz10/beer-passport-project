"""Guarded, local-only agent worktrees. No remote writes or permission changes."""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import tomllib

NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}\Z")
BRANCH = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*\Z")
PROTECTED = ("main", "master", "release", "staging", "production", "prod")
SENSITIVE = re.compile(r"(^|/)(\.git|\.env(?:\..*)?|.*\.(?:pem|key|p12|pfx)|credentials(?:\..*)?)(/|$)", re.I)


def git(repo, *args, data=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    p = subprocess.run(["git", "--no-optional-locks", *args], cwd=repo, input=data,
                       capture_output=True, env={**env, "GIT_TERMINAL_PROMPT": "0"})
    if p.returncode:
        raise ValueError("Git operation failed: " + args[0])
    return p.stdout


def canonical(path):
    """Reject traversal and symlinks, including existing parent components."""
    p = Path(path).expanduser()
    if not p.is_absolute() or ".." in p.parts:
        raise ValueError("An absolute path without traversal is required")
    for part in (*reversed(p.parents), p):
        if part.is_symlink():
            raise ValueError("Symlink paths are not permitted")
    return p


def within(path, parent):
    return path == parent or parent in path.parents


def safe_root(path, allowed):
    p = canonical(path)
    home = Path.home().resolve()
    temp_roots = {Path("/tmp"), Path("/private/tmp"), Path("/var/tmp"),
                  Path("/private/var/tmp"), Path("/private/var/folders"), Path("/var/folders"),
                  Path(tempfile.gettempdir()).resolve()}
    if p in (Path("/"), home) or any(within(p, t) for t in temp_roots):
        raise ValueError("Use a dedicated persistent root outside temporary directories")
    if not any(within(p, a) and p != a for a in allowed):
        raise ValueError("Worktree root is outside the configured Safe Git allowlist")
    for q in (p, *p.parents):
        if q.exists():
            s = q.stat()
            if s.st_uid not in (0, os.getuid()) or s.st_mode & 0o022:
                raise ValueError("Worktree root must be user-owned and not group/world writable")
            if not q.is_dir():
                raise ValueError("Worktree root must be a directory")
    nearest = next(q for q in (p, *p.parents) if q.exists())
    if nearest.stat().st_uid != os.getuid():
        raise ValueError("Worktree root must be created under a user-owned directory")
    if any((q / ".git").exists() for q in (p, *p.parents)):
        raise ValueError("Worktree root must be outside Git checkouts")
    return p


class SafeGit:
    def __init__(self, config=None):
        config = config or Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "config.toml"
        try:
            c = tomllib.loads(Path(config).read_text())["mcp_servers"]["codex_safe_git"]
            if not c.get("enabled", True) or "self_check" not in c.get("enabled_tools", []):
                raise ValueError("Safe Git self_check must be enabled")
            self.enabled = set(c["enabled_tools"])
            self.command = [c["command"], *c.get("args", [])]
            self.env = c.get("env", {})
            roots = self.env["CODEX_SAFE_GIT_ALLOWED_REPO_ROOTS"].split(os.pathsep)
            self.allowed = [canonical(p) for p in roots if p]
            self.protected = tuple(self.env.get("CODEX_SAFE_GIT_PROTECTED_BRANCHES", "").split(","))
        except (OSError, KeyError, TypeError, tomllib.TOMLDecodeError) as e:
            raise ValueError("Cannot read the configured Safe Git policy") from e

    def call(self, tool, arguments):
        if tool not in self.enabled:
            raise ValueError("Required Safe Git tool is not enabled: " + tool)
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                "protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "agent-worktree-preflight", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": tool, "arguments": arguments}},
        ]
        try:
            result = subprocess.run(self.command, input="".join(json.dumps(m) + "\n" for m in messages),
                                    capture_output=True, text=True, timeout=15,
                                    env={**os.environ, **self.env})
            reply = next(json.loads(line) for line in result.stdout.splitlines()
                         if json.loads(line).get("id") == 2)["result"]
            info = reply.get("structuredContent", {})
            if result.returncode or reply.get("isError") or info.get("result") != "ok":
                raise ValueError("Safe Git refused " + tool)
            return info
        except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError) as e:
            raise ValueError("Safe Git " + tool + " failed; inspect its configuration and audit health") from e

    def check(self, repo):
        info = self.call("self_check", {"repo_path": str(repo)})
        if info.get("checksum_status") != "matched" or not info.get("audit_log_writable"):
            raise ValueError("Safe Git checksum or audit health failed")

    def create(self, repo, dest, branch, base):
        args = {"repo_path": str(repo), "worktree_path": str(dest), "branch_name": branch}
        if base:
            args["base_branch"] = base
        return self.call("create_worktree", args)


def root_repo(repo, expected, policy):
    repo = canonical(repo)
    if Path(git(repo, "rev-parse", "--show-toplevel").decode().strip()) != repo:
        raise ValueError("Repository path must be an exact worktree root")
    origin = git(repo, "remote", "get-url", "origin").decode().strip()
    # Keep origin credentials out of output and refuse ambiguous identities.
    from urllib.parse import urlsplit
    def identity(url):
        if url.startswith("git@") and ":" in url:
            host, name = url[4:].split(":", 1)
        else:
            u = urlsplit(url)
            if u.scheme not in ("https", "ssh") or u.password or u.query or u.fragment:
                raise ValueError("Unsupported remote identity")
            if u.username and not (u.scheme == "ssh" and u.username == "git"):
                raise ValueError("Remote credentials are not permitted")
            host, name = u.hostname, u.path
        if not host or not name:
            raise ValueError("Invalid remote identity")
        return host.lower(), name.strip("/").removesuffix(".git")
    if identity(origin) != identity(expected):
        raise ValueError("Origin does not match the expected repository")
    policy.check(repo)
    common = (repo / git(repo, "rev-parse", "--git-common-dir").decode().strip()).resolve()
    if not os.access(common, os.W_OK):
        raise ValueError("Git metadata is not writable")
    return repo, common


def branch_ok(repo, branch, protected):
    if (not BRANCH.fullmatch(branch) or ".." in branch or branch.endswith(("/", "."))
            or any(branch == p or branch.startswith(p + "/") for p in (*PROTECTED, *protected) if p)):
        raise ValueError("Invalid or protected branch")
    git(repo, "check-ref-format", "--branch", branch)


def revision(repo, ref):
    if not BRANCH.fullmatch(ref) or ".." in ref:
        raise ValueError("Invalid base reference")
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def registered(repo):
    return [Path(x[9:]) for x in git(repo, "worktree", "list", "--porcelain", "-z").decode().split("\0")
            if x.startswith("worktree ")]


def safe_name(name):
    if not NAME.fullmatch(name) or name in (".", ".."):
        raise ValueError("Invalid worktree or owner name")


@contextlib.contextmanager
def locked(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    canonical(root)
    lock = root / ".management-lock"
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        if os.fstat(fd).st_uid != os.getuid():
            raise ValueError("Ownership lock belongs to another user")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def record_path(root, name):
    safe_name(name)
    return root / (".owner-" + name + ".json")


def preflight(repo, root, name, branch, base, owner, policy):
    safe_name(name)
    safe_name(owner)
    branch_ok(repo, branch, policy.protected)
    dest = canonical(root / name)
    record = record_path(root, name)
    if dest.exists() or record.exists() or record.is_symlink():
        raise ValueError("Worktree or ownership record already exists")
    if any(within(dest, p) or within(p, dest) for p in registered(repo)):
        raise ValueError("Destination overlaps a registered worktree")
    if git(repo, "branch", "--list", branch).strip():
        raise ValueError("Branch already exists; choose a new branch")
    sha = revision(repo, base)
    if git(repo, "status", "--porcelain=v1", "--untracked-files=all"):
        raise ValueError("Safe Git requires a clean source checkout; select --source-repo")
    if revision(repo, "HEAD") == sha:
        local_base = None
    else:
        branches = git(repo, "for-each-ref", "--format=%(refname:strip=2)", "--points-at=" + sha,
                       "refs/heads").decode().splitlines()
        if not branches:
            raise ValueError("Safe Git requires a local branch at the requested base revision")
        local_base = base if base in branches else sorted(branches)[0]
    if "create_worktree" not in policy.enabled:
        raise ValueError("Safe Git create_worktree is not enabled")
    return dest, record, sha, local_base


def create(repo, common, root, name, branch, base, owner, policy):
    dest, record, sha, local_base = preflight(repo, root, name, branch, base, owner, policy)
    try:
        result = policy.create(repo, dest, branch, local_base)
    except ValueError as e:
        raise ValueError("Safe Git creation failed; inspect the worktree list and audit before retrying") from e
    # Never remove a newly created worktree on a failed postflight.
    try:
        if result.get("head_commit") != sha or revision(dest, "HEAD") != sha:
            raise ValueError("Created worktree has an unexpected revision")
        policy.check(dest)
        info = {"path": str(dest), "common": str(common), "branch": branch,
                "base": sha, "owner": owner, "uid": os.getuid()}
        fd = os.open(record, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(info, f, indent=2)
            f.write("\n")
    except (OSError, ValueError) as e:
        raise ValueError(f"Created {dest}, but postflight failed; preserve it and inspect ownership") from e
    return info


def snapshot(source):
    if git(source, "ls-files", "-u", "-z"):
        raise ValueError("Resolve merge conflicts before recovery")
    staged_names = git(source, "diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD")
    changed_names = git(source, "diff", "--no-renames", "--name-only", "-z")
    untracked = git(source, "ls-files", "--others", "--exclude-standard", "-z")
    names = [os.fsdecode(x) for x in (staged_names + changed_names + untracked).split(b"\0") if x]
    for name in names:
        rel = Path(name)
        if rel.is_absolute() or ".." in rel.parts or SENSITIVE.search(name):
            raise ValueError("Recovery includes a sensitive or unsafe path; preserve it manually")
        canonical(source / rel)
        p = source / rel
        if p.exists() and not p.is_file():
            raise ValueError("Recovery of directories or special files is not supported")
    modes = git(source, "ls-files", "--stage", "-z").split(b"\0")
    for row in modes:
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        if meta.split()[0] in (b"120000", b"160000") and os.fsdecode(name) in names:
            raise ValueError("Recovery of symlinks or submodules requires manual review")
    options = ("--binary", "--full-index", "--no-ext-diff", "--no-textconv", "--no-renames")
    staged = git(source, "diff", "--cached", *options, "HEAD")
    unstaged = git(source, "diff", *options)
    files = {}
    for item in untracked.split(b"\0"):
        if item:
            name = os.fsdecode(item)
            path = source / name
            files[name] = (path.read_bytes(), stat.S_IMODE(path.stat().st_mode))
    return staged, unstaged, files


def recover(repo, common, root, source, name, branch, owner, policy, apply):
    source = canonical(source)
    if source not in registered(repo):
        raise ValueError("Recovery source is not a registered worktree of this repository")
    if source.stat().st_uid != os.getuid():
        raise ValueError("Recovery source belongs to another user")
    sha = revision(source, "HEAD")
    staged, unstaged, files = snapshot(source)
    if not apply:
        return {"source": str(source), "base": sha, "staged": bool(staged),
                "unstaged": bool(unstaged), "untracked_files": len(files), "apply": False}
    info = create(repo, common, root, name, branch, sha, owner, policy)
    dest = Path(info["path"])
    if staged:
        git(dest, "apply", "--index", "--binary", "-", data=staged)
    if unstaged:
        git(dest, "apply", "--binary", "-", data=unstaged)
    for name, (content, mode) in files.items():
        target = canonical(dest / name)
        target.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
        with os.fdopen(fd, "wb") as f:
            f.write(content)
        if stat.S_IMODE(target.stat().st_mode) != mode:
            raise ValueError("Untracked file permissions differ; preserve both worktrees for review")
    if snapshot(source) != (staged, unstaged, files):
        raise ValueError("Source changed during recovery; preserve both worktrees for review")
    if snapshot(dest) != (staged, unstaged, files):
        raise ValueError("Recovered state differs; preserve both worktrees for review")
    return info


def owned(root, name, common, owner=None):
    path = record_path(root, name)
    if path.is_symlink() or not path.is_file():
        raise ValueError("No safe ownership record")
    metadata = path.stat()
    if metadata.st_uid != os.getuid() or metadata.st_mode & 0o077:
        raise ValueError("Unsafe ownership record permissions")
    info = json.loads(path.read_text())
    if not isinstance(info, dict) or not all(isinstance(info.get(k), str) for k in
                                               ("path", "common", "branch", "base", "owner")):
        raise ValueError("Invalid ownership record")
    if (info.get("uid") != os.getuid() or info.get("common") != str(common) or
            info.get("path") != str(root / name) or (owner and info.get("owner") != owner)):
        raise ValueError("Ownership conflict")
    canonical(info["path"])
    return info


def cleanup(repo, common, root, name, owner, confirm, policy):
    info = owned(root, name, common, owner)
    dest = Path(info["path"])
    policy.check(dest)
    branch = git(dest, "symbolic-ref", "--short", "HEAD").decode().strip()
    if branch != info["branch"] or dest not in registered(repo):
        raise ValueError("Worktree identity changed")
    if git(dest, "status", "--porcelain=v1", "--untracked-files=all", "--ignored", "-z"):
        raise ValueError("Dirty, untracked or ignored files prevent cleanup")
    if revision(dest, "HEAD") != info["base"]:
        raise ValueError("Branch has commits beyond its recorded base; preserve it")
    if not confirm:
        return {"path": str(dest), "action": "would remove clean worktree", "branch_preserved": branch}
    if confirm != str(dest):
        raise ValueError("Confirmation must exactly match the worktree path")
    git(repo, "worktree", "remove", str(dest))
    record_path(root, name).unlink()
    return {"path": str(dest), "removed": True, "branch_preserved": branch}


def main(argv, repos, workspace):
    parser = argparse.ArgumentParser(prog="bp worktree")
    parser.add_argument("action", choices=("preflight", "create", "list", "doctor", "recover", "cleanup"))
    parser.add_argument("repo", choices=sorted(repos))
    parser.add_argument("--name")
    parser.add_argument("--branch")
    parser.add_argument("--base")
    parser.add_argument("--owner")
    parser.add_argument("--source")
    parser.add_argument("--source-repo", help="Clean registered checkout for Safe Git creation")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args(argv)
    try:
        policy = SafeGit()
        root = safe_root(os.environ.get("BP_AGENT_WORKTREE_ROOT", str(workspace / ".agent-worktrees")), policy.allowed)
        repo, common = root_repo(*repos[args.repo], policy)
        if args.source_repo:
            selected, selected_common = root_repo(args.source_repo, repos[args.repo][1], policy)
            if selected_common != common or selected not in registered(repo):
                raise ValueError("Source checkout is not registered to the expected repository")
            repo = selected
        if args.action == "doctor":
            result = {"root": str(root), "repo": str(repo), "safe_git": "verified",
                      "root_exists": root.exists(), "git_metadata_writable": True}
        elif args.action == "list":
            result = []
            if root.exists():
                for p in sorted(root.glob(".owner-*.json")):
                    name = p.name[len(".owner-"):-len(".json")]
                    try:
                        result.append(owned(root, name, common))
                    except ValueError:
                        continue
        else:
            if not args.name or not args.owner:
                raise ValueError("--name and --owner are required")
            if args.action in ("preflight", "create", "recover") and not args.branch:
                raise ValueError("--branch is required")
            if args.action in ("preflight", "create") and not args.base:
                raise ValueError("--base is required")
            if args.action == "recover" and not args.source:
                raise ValueError("--source is required")
            if args.action == "cleanup" and args.apply and not args.confirm:
                raise ValueError("--apply requires --confirm with the exact worktree path")
            mutate = args.action == "create" or (args.action in ("recover", "cleanup") and args.apply)
            with locked(root) if mutate else contextlib.nullcontext():
                if args.action == "preflight":
                    dest, _, sha, _ = preflight(repo, root, args.name, args.branch, args.base, args.owner, policy)
                    result = {"path": str(dest), "base": sha, "branch": args.branch, "ready": True}
                elif args.action == "create":
                    result = create(repo, common, root, args.name, args.branch, args.base, args.owner, policy)
                elif args.action == "recover":
                    result = recover(repo, common, root, args.source, args.name, args.branch, args.owner, policy, args.apply)
                else:
                    result = cleanup(repo, common, root, args.name, args.owner, args.confirm if args.apply else None, policy)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        print("bp worktree: " + str(e), file=sys.stderr)
        return 2
