"""Read-only Docker observations for explaining a rejected Compose snapshot."""
import json
import subprocess


def _run(args, root):
    try:
        result = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=5)
        return result.stdout if result.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def observe(root, compose, project):
    """Return only selected operational fields. Never serialize container environment."""
    ids = _run(["docker", "ps", "-a", "--no-trunc", "--filter",
                "label=com.docker.compose.project=" + project, "--format", "{{.ID}}"], root)
    if ids is None:
        return None
    result = []
    for cid in ids.splitlines():
        if len(cid) != 64 or any(c not in "0123456789abcdef" for c in cid):
            return None
        template = ('{{json .Config.Labels}}{{"\\n"}}{{json .State}}{{"\\n"}}'
                    '{{json .HostConfig.PortBindings}}{{"\\n"}}{{json .Mounts}}')
        raw = _run(["docker", "inspect", "--format", template, cid], root)
        if raw is None:
            return None
        try:
            labels, state, ports, mounts = [json.loads(line) for line in raw.splitlines()]
            service = labels.get("com.docker.compose.service")
            if labels.get("com.docker.compose.project") != project or service not in ("postgres", "api"):
                continue
            hashed = _run(["docker", "compose", "-p", project, "-f", str(compose),
                           "config", "--hash", service], root)
            fields = (hashed or "").split()
            match = (labels.get("com.docker.compose.config-hash") == fields[1]
                     if len(fields) == 2 and fields[0] == service else None)
            source = labels.get("com.docker.compose.project.config_files", "")
            expected_legacy = str(root / "docker-compose.yml")
            source_kind = ("local" if source == str(compose) else
                           "legacy" if source == expected_legacy else "other or unknown")
            expected_port = "5432/tcp" if service == "postgres" else "3000/tcp"
            bindings = (ports or {}).get(expected_port) or []
            loopback = [str(b.get("HostPort")) for b in bindings if b.get("HostIp") == "127.0.0.1"
                        and str(b.get("HostPort", "")).isdigit()]
            volume = any(m.get("Type") == "volume" and
                         m.get("Name") == project + "_beerpassport-postgres-data" and
                         m.get("Destination") == "/var/lib/postgresql/data" for m in mounts)
            result.append(dict(id=cid[:12], service=service, running=state.get("Running") is True,
                               health=(state.get("Health") or {}).get("Status", "none"),
                               source=source_kind, config_matches=match, loopback_ports=loopback,
                               expected_volume=volume if service == "postgres" else None))
        except (ValueError, TypeError, AttributeError):
            return None
    return result
