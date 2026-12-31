"""Evidence recorded by the existing service manager for later absence checks."""
import hashlib
import errno
import socket
import json
import os
from pathlib import Path
import subprocess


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
