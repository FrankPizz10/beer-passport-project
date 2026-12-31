"""Evidence recorded by the existing service manager for later absence checks."""
import hashlib
import errno
import socket
import json
import os
from pathlib import Path
import subprocess
import shlex


def checkout_continuity(root, source, recorded, current):
    """Verify a remounted checkout against Git registration and its recorded history."""
    if (not current or recorded.get("root") != str(root.resolve()) or
            recorded.get("inode") is None or recorded["inode"] != current.get("inode") or
            recorded.get("device") is None or current.get("device") is None):
        return False
    def git(path, *args):
        result = subprocess.run(["git", "--no-optional-locks", *args], cwd=path,
                                capture_output=True, text=True, timeout=4)
        if result.returncode:
            raise ValueError("Git evidence unavailable")
        return result.stdout.strip()
    try:
        if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root.resolve():
            return False
        common = lambda p: (p / git(p, "rev-parse", "--git-common-dir")).resolve()
        if common(root) != common(source):
            return False
        registered = git(root, "worktree", "list", "--porcelain", "-z").split("\0")
        if "worktree " + str(root.resolve()) not in registered:
            return False
        revision = recorded.get("revision")
        if not isinstance(revision, str) or len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            return False
        git(root, "merge-base", "--is-ancestor", revision, "HEAD")
        return True
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def _mcp_tool_process(pid, cache):
    """Recognize specific MCP servers launched by the Codex MCP host."""
    def details(number):
        if number not in cache:
            try:
                fields = []
                for field in ("ppid", "comm", "args"):
                    result = subprocess.run(["ps", "-ww", "-p", str(number), "-o", field + "="],
                                            capture_output=True, text=True, timeout=3)
                    if result.returncode or not result.stdout.strip():
                        cache[number] = None
                        return None
                    fields.append(result.stdout.strip())
                cache[number] = (int(fields[0]), Path(fields[1]).name, shlex.split(fields[2]))
            except (OSError, ValueError, subprocess.SubprocessError):
                cache[number] = None
        return cache[number]

    item = details(pid)
    if not item:
        return False
    parent, executable, args = item
    host = details(parent)
    is_host = bool(host and host[1] == "codex" and any(
        a in ("--mcp-launch-cwd", "--plugin-mcp-launch-cwd") for a in host[2]))
    names = {Path(a).name.split("@")[0].split("==")[0] for a in args}
    if is_host:
        return (executable == "codex-safe-git-mcp" or
                (executable == "docker" and args[-3:] == ["mcp", "gateway", "run"]) or
                (executable in ("uv", "uvx") and "uvx" in args[:3] and
                 "mcp-proxy-for-aws" in names) or
                (executable == "java" and args[-2:] == ["mcp", "--no-viewer"]))
    # Only these specific helper forms inherit the exemption from a verified server.
    if executable == "docker-mcp" and args[-3:] == ["mcp", "gateway", "run"]:
        return bool(host and host[1] == "docker" and _mcp_tool_process(parent, cache))
    if executable.startswith("python") and "mcp-proxy-for-aws" in names:
        return bool(host and host[1] in ("uv", "uvx") and _mcp_tool_process(parent, cache))
    return False


def legacy_processes_absent(root, issues=None):
    """Allow verified tooling working directories, but preserve unexplained processes."""
    def blocked(message):
        if issues is not None:
            issues.append(message)
        return False
    try:
        result = subprocess.run(["lsof", "-nP", "-a", "-u", str(os.getuid()), "-d", "cwd", "-Fpcn"],
                                capture_output=True, text=True, timeout=8)
        if result.returncode or result.stderr or not result.stdout.startswith("p"):
            return blocked("Working-directory inventory is unavailable")
        command = ""
        pid = None
        cache = {}
        for line in result.stdout.splitlines():
            if line.startswith("p"):
                pid = int(line[1:]) if line[1:].isdigit() else None
                command = ""
            elif line.startswith("c"):
                command = line[1:]
            elif line.startswith("n") and line[1:].startswith("/"):
                cwd = Path(line[1:])
                if ((cwd == root.resolve() or root.resolve() in cwd.parents) and command not in
                        ("Code Helper (Plugin)", "DTServiceHub") and
                        not (pid and _mcp_tool_process(pid, cache))):
                    return blocked("Process " + str(pid or "unknown") +
                                   " uses the checkout and could not be identified as tooling")
        # Check detached launchers whose cwd may have changed. Never print arguments.
        result = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True,
                                text=True, timeout=5)
        if result.returncode or not result.stdout.strip():
            return blocked("Detached launcher inventory is unavailable")
        markers = ("ios-simulator.sh", "firebase emulators", "firebase-tools", "expo start",
                   "react-native start", "metro start")
        if any(str(root.resolve()) in row and any(m in row for m in markers)
               for row in result.stdout.splitlines()):
            return blocked("A possible mobile or Auth launcher still references the checkout")
        return True
    except (OSError, subprocess.SubprocessError):
        return blocked("Process inventory is unavailable")


def simulator_states():
    try:
        result = subprocess.run(["xcrun", "simctl", "list", "devices", "--json"],
                                capture_output=True, text=True, timeout=6)
        if result.returncode:
            return None
        devices = [d for group in json.loads(result.stdout)["devices"].values() for d in group]
        states = {}
        for device in devices:
            udid = device.get("udid", "").upper()
            if not udid or udid in states:
                return None
            states[udid] = device.get("state")
        return states
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return None


def device_shutdown(udid):
    states = simulator_states()
    return bool(states is not None and states.get(str(udid).upper()) == "Shutdown")


def configuration(root, component, identity, command=None):
    files = {"auth": ["firebase.json", "package.json"],
             "mobile": ["package.json", "scripts/ios-simulator.sh"],
             "franksim": ["package.json"],
             "admin": ["package.json", "scripts/dev-local.sh"],
             "shared": ["docker-compose.local.yml"]}[component]
    paths = [root / f for f in files]
    if component == "franksim":
        if not command or len(command) < 2 or not Path(command[1]).is_absolute():
            raise ValueError("Frank launcher configuration is unknown")
        paths.append(Path(command[1]))
    digest = hashlib.sha256()
    for path in paths:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Service configuration is unavailable")
        digest.update(str(path).encode() + b"\0" + path.read_bytes())
    if component == "auth":
        config = json.loads((root / "firebase.json").read_text()).get("emulators", {})
        ports = {9099, 4400, 4000}
        ports.update(v["port"] for v in config.values() if isinstance(v, dict) and "port" in v)
    elif component in ("mobile", "franksim"):
        ports = {int(identity["metro_port"])}
    elif component == "admin":
        ports = {3001, 4100}
    else:
        ports = {int(identity["postgres_port"]), int(identity["api_port"])}
    if not ports or any(type(p) is not int or not 0 < p < 65536 for p in ports):
        raise ValueError("Service ports are unknown")
    return dict(ports=sorted(ports), config_hash=digest.hexdigest(),
                config_paths=[str(p) for p in paths])


def child_identity(pid):
    try:
        pgid = os.getpgid(pid)
        result = subprocess.run(["ps", "-p", str(pid), "-o", "lstart="], capture_output=True,
                                text=True, timeout=3, check=False)
        started = result.stdout.strip()
        if result.returncode or not started or pgid != pid:
            return None
        return dict(pid=pid, pgid=pgid, started=started)
    except (OSError, subprocess.SubprocessError):
        return None


def group_absent(child):
    if (not isinstance(child, dict) or type(child.get("pgid")) is not int or child["pgid"] <= 0
            or child.get("pid") != child["pgid"] or not child.get("started")):
        return False
    try:
        result = subprocess.run(["ps", "-axo", "uid=,pid=,pgid=,lstart="],
                                capture_output=True, text=True, timeout=5, check=False)
        if result.returncode:
            return False
        rows = result.stdout.splitlines()
        if not rows:
            return False
        for row in rows:
            parts = row.split()
            if len(parts) < 8 or not all(x.isdigit() for x in parts[:3]):
                return False
            # A reused group or PID is unresolved too.
            if int(parts[1]) == child.get("pid") or int(parts[2]) == child["pgid"]:
                return False
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def checkout_cwds_absent(root):
    """Inspect only cwd names for this user's processes, never command arguments."""
    try:
        result = subprocess.run(["lsof", "-nP", "-a", "-u", str(os.getuid()), "-d", "cwd", "-Fpn"],
                                capture_output=True, text=True, timeout=8, check=False)
        if result.returncode != 0 or result.stderr or not result.stdout.startswith("p"):
            return False
        root = root.resolve()
        for line in result.stdout.splitlines():
            if line.startswith("n") and line[1:].startswith("/"):
                cwd = Path(line[1:])
                if cwd == root or root in cwd.parents:
                    return False
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def ipv6_listener_absent(port):
    try:
        with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            result = sock.connect_ex(("::1", port))
            return result in (errno.ECONNREFUSED, errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT, errno.EADDRNOTAVAIL)
    except OSError as error:
        return error.errno in (errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT, errno.EADDRNOTAVAIL)


def container_resources_absent(identity):
    project = identity.get("compose_project")
    ids = identity.get("containers")
    if (not isinstance(project, str) or not project or not isinstance(ids, list) or not ids or
        any(not isinstance(i, str) or len(i) != 64 for i in ids)):
        return False
    try:
        result = subprocess.run(["docker", "ps", "-a", "--no-trunc", "--format", "{{.ID}}",
                                 "--filter", "label=com.docker.compose.project=" + project],
                                capture_output=True, text=True, timeout=5, check=False)
        if result.returncode:
            return False
        if result.stdout.strip():
            return False
        all_ids = subprocess.run(["docker", "ps", "-a", "--no-trunc", "--format", "{{.ID}}"],
                                 capture_output=True, text=True, timeout=5, check=False)
        return all_ids.returncode == 0 and not set(ids).intersection(all_ids.stdout.splitlines())
    except (OSError, subprocess.SubprocessError):
        return False
