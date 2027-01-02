"""Thin, repository-local BeerPassport command dispatcher."""
import os
import errno
import json
import time
import uuid
import signal
import socket
import secrets
import shutil
import tempfile
import contextlib
import fcntl
import threading
import urllib.request
from pathlib import Path
import subprocess
import sys
if __package__:
    from scripts import startup
    from scripts.startup import PROJECTS, is_expected_origin, probe
    from scripts import franksim, bp_views, bp_dashboard, bp_fix, bp_force, bp_provenance, bp_resources, bp_presentation, agent_worktrees
else:  # direct execution of scripts/test_bp_cli.py
    import startup
    from startup import PROJECTS, is_expected_origin, probe
    import franksim
    import bp_views
    import bp_dashboard
    import bp_fix
    import bp_force
    import bp_provenance
    import bp_resources
    import bp_presentation
    import agent_worktrees

auth_ready = franksim.auth_ready
frank_checkout = franksim.checkout

HUB = Path(__file__).resolve().parents[1]
WORKSPACE = HUB.parent if (HUB.parent / "Frontend").is_dir() else HUB.parents[1]
DEFAULTS = {
    "hub": HUB,
    "mobile": WORKSPACE / "Frontend" / "beer-passport",
    "server": WORKSPACE / "Backend" / "beer-passport-server",
    "admin": WORKSPACE / "Admin" / "beer-passport-admin",
}
ENV_KEYS = {name: f"BP_{name.upper()}_ROOT" for name in DEFAULTS}
GIT_DIR = HUB / ".git"
if GIT_DIR.is_file():
    GIT_DIR = (HUB / GIT_DIR.read_text().strip().removeprefix("gitdir: ")).resolve()
COMMON_GIT_DIR = GIT_DIR.parent.parent if GIT_DIR.parent.name == "worktrees" else GIT_DIR
RUNS = GIT_DIR / "bp-runs"
LOCKS = GIT_DIR / "bp-locks"
IOS_OWNERS = Path("/tmp") / f"beerpassport-ios-owners-{os.getuid()}"


def _paired_ios_status():
    if not IOS_OWNERS.exists():
        return []
    rows = []
    try:
        stat = IOS_OWNERS.lstat()
        if IOS_OWNERS.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise OSError("unsafe ownership directory")
        for entry in IOS_OWNERS.iterdir():
            if entry.is_symlink():
                rows.append({"component": "ios-device", "device": entry.name, "state": "unknown"})
                continue
            if not entry.is_dir():
                continue
            try:
                record = json.loads((entry / "owner.json").read_text())
                if (not isinstance(record, dict) or type(record.get("pid")) is not int or record["pid"] <= 0 or
                        not isinstance(record.get("identity"), str) or not record["identity"]):
                    raise ValueError("invalid process identity")
                ps = subprocess.run(["ps", "-p", str(record["pid"]), "-o", "lstart="],
                                    capture_output=True, text=True, timeout=2)
                if ps.returncode == 0 and ps.stdout.strip():
                    state = "live" if ps.stdout.strip() == record["identity"] else "stale"
                else:
                    try:
                        os.kill(record["pid"], 0)
                        state = "unknown"
                    except ProcessLookupError:
                        state = "stale"
                    except OSError:
                        state = "unknown"
                rows.append({"component": "ios-device", "device": entry.name,
                             "owner": record["owner"], "checkout": record["root"], "state": state})
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
                rows.append({"component": "ios-device", "device": entry.name, "state": "unknown"})
    except OSError:
        rows.append({"component": "ios-device", "state": "unknown"})
    return rows


@contextlib.contextmanager
def _paired_ios_guard(include_legacy=False, device=None):
    """Serialize shared shutdown with simulator lease admission."""
    IOS_OWNERS.mkdir(mode=0o700, exist_ok=True)
    stat = IOS_OWNERS.lstat()
    if IOS_OWNERS.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise RuntimeError("unsafe iOS ownership directory")
    with (IOS_OWNERS / "admission.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if device is None and any(IOS_OWNERS.glob("shared-borrow-*.json")):
            raise RuntimeError("a simulator startup or session reserves shared services")
        for entry in IOS_OWNERS.iterdir():
            if entry.is_symlink():
                raise RuntimeError("unsafe iOS ownership record")
            if not entry.is_dir():
                continue
            try:
                owner = json.loads((entry / "owner.json").read_text())["owner"]
            except (OSError, ValueError, KeyError):
                raise RuntimeError("unreadable iOS ownership record")
            if owner not in ("legacy", "frank", "codex"):
                raise RuntimeError("unknown iOS ownership record")
            if device is not None and entry.name.upper() != str(device).upper():
                continue
            if owner in ("frank", "codex") or include_legacy or device is not None:
                raise RuntimeError(f"iOS session ({owner}) may depend on shared services")
        yield


@contextlib.contextmanager
def _service_admission():
    """Exclude recovery while a local Auth borrower is being admitted."""
    IOS_OWNERS.mkdir(mode=0o700, exist_ok=True)
    stat = IOS_OWNERS.lstat()
    if IOS_OWNERS.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise RuntimeError("unsafe iOS ownership directory")
    with (IOS_OWNERS / "admission.lock").open("a") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("local recovery is in progress") from error
        yield


@contextlib.contextmanager
def _shared_borrow_reservation():
    """Reserve before checking services and retain through the manager lifetime."""
    IOS_OWNERS.mkdir(mode=0o700, exist_ok=True)
    stat = IOS_OWNERS.lstat()
    if IOS_OWNERS.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise RuntimeError("unsafe iOS ownership directory")
    path = IOS_OWNERS / f"shared-borrow-{uuid.uuid4().hex}.json"
    with (IOS_OWNERS / "admission.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        pending_auth = COMMON_GIT_DIR / "bp-auth-pending.json"
        if pending_auth.exists() or pending_auth.is_symlink():
            raise RuntimeError("pending Auth recovery; preserve sessions until it is resolved")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as record:
            json.dump({"pid": os.getpid(), "purpose": "franksim"}, record)
    try:
        yield path.name
    finally:
        with (IOS_OWNERS / "admission.lock").open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX)
            path.unlink(missing_ok=True)


def _apply_frank_text_size(proc, identity, timeout=120):
    """Set standard text only while this launcher's device lease is live."""
    device = identity.get("simulator_udid", "")
    try:
        if str(uuid.UUID(device)).upper() != device.upper():
            raise ValueError("noncanonical simulator identifier")
    except (ValueError, AttributeError, TypeError):
        print("bp: invalid Frank simulator identifier; text size was not changed", file=sys.stderr)
        return
    deadline = time.monotonic() + timeout
    while proc.poll() is None and time.monotonic() < deadline:
        try:
            info = IOS_OWNERS.lstat()
            if IOS_OWNERS.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise OSError("unsafe simulator ownership directory")
            with (IOS_OWNERS / "admission.lock").open("a") as guard:
                fcntl.flock(guard, fcntl.LOCK_EX)
                path = IOS_OWNERS / device.upper() / "owner.json"
                if path.parent.is_symlink() or path.is_symlink():
                    raise OSError("unsafe simulator ownership record")
                record = json.loads(path.read_text())
                if (record.get("owner") != "frank" or record.get("pid") != proc.pid
                        or record.get("root") != identity.get("root")):
                    print("bp: Frank's device lease changed; text size was not changed", file=sys.stderr)
                    return
                ps = subprocess.run(["ps", "-p", str(proc.pid), "-o", "lstart="],
                                    capture_output=True, text=True, timeout=2)
                if not ps.stdout.strip() or ps.stdout.strip() != record.get("identity"):
                    print("bp: cannot verify Frank's launcher; text size was not changed", file=sys.stderr)
                    return
                result = subprocess.run(["xcrun", "simctl", "ui", device, "content_size", "large"],
                                        capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("bp: Frank's simulator uses standard text size", flush=True)
                    return
        except (FileNotFoundError, json.JSONDecodeError, subprocess.TimeoutExpired):
            pass  # The launcher may not have acquired and booted its device yet.
        except OSError as error:
            print(f"bp: could not set Frank's text size: {error}", file=sys.stderr)
            return
        time.sleep(.5)
    if proc.poll() is None:
        print("bp: could not verify standard text size; inspect Frank's simulator settings", file=sys.stderr)


def _run_id():
    return f"{int(time.time())}-{uuid.uuid4().hex[:10]}"


def _lease_path(component):
    return RUNS / f"{component}.json"


def _identity(root, component, mode):
    """Stable local identity used to recheck ownership before shutdown."""
    try:
        stat = root.stat()
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                                capture_output=True, text=True, timeout=2, check=False)
        if result.returncode != 0:
            return None
        revision = result.stdout.strip()
        identity = {"component": component, "root": str(root.resolve()), "mode": mode,
                    "revision": revision, "device": stat.st_dev, "inode": stat.st_ino}
        if component == "mobile":
            owner = os.environ.get("IOS_SIMULATOR_OWNER", "legacy")
            identity.update(simulator_owner=owner,
                            simulator_udid=os.environ.get("IOS_SIMULATOR_UDID", ""),
                            simulator_name=os.environ.get("IOS_SIMULATOR_NAME", ""),
                            metro_port={"frank": "8081", "codex": "8082"}.get(
                                owner, os.environ.get("IOS_METRO_PORT", "8081")),
                            account=os.environ.get("IOS_SIMULATOR_TEST_ACCOUNT", "alex")
                            if mode == "synthetic" else "")
        return identity
    except (OSError, subprocess.TimeoutExpired):
        return None


def _port_state(port):
    try:
        with socket.socket() as sock:
            sock.settimeout(.2)
            result = sock.connect_ex(("127.0.0.1", port))
            return "busy" if result == 0 else "free" if result == errno.ECONNREFUSED else "unknown"
    except OSError:
        return "unknown"


def _shared_runtime(root):
    """Shared stack settings; kept in one seam for isolated lifecycle tests."""
    return {"compose": root / "docker-compose.local.yml", "project": "beerpassport-local",
            "postgres_port": 54329, "api_port": 3000}


def _write_lease(component, value):
    RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = _lease_path(component)
    fd, temp = tempfile.mkstemp(prefix=".lease-", dir=RUNS)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _read_lease(component):
    try:
        value = json.loads(_lease_path(component).read_text())
        return value if isinstance(value, dict) else {"_invalid": True}
    except FileNotFoundError:
        return None
    except OSError:
        return {"_invalid": True}
    except ValueError:
        return {"_invalid": True}


def _compose_snapshot(root, compose, project, allow_legacy_postgres=False, diagnostics=None,
                      postgres_port=54329, api_port=3000):
    """Verify a small allowlist of Compose identities without reading container env."""
    def fail(reason):
        if diagnostics is not None:
            diagnostics.append(reason)
        return None

    cmd = ["docker", "compose", "-p", project, "-f", str(compose), "ps", "--all", "--format", "json"]
    try:
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True,
                                timeout=5, check=False)
    except FileNotFoundError:
        return fail("Docker CLI is missing from PATH. Check command -v docker.")
    except subprocess.TimeoutExpired:
        return fail("Docker Compose timed out. Check docker info and Docker Desktop.")
    except OSError:
        return fail("Docker CLI could not run. Check its executable and permissions.")
    if result.returncode != 0:
        detail = result.stderr.lower()
        if "permission denied" in detail or "operation not permitted" in detail:
            return fail("Docker access was denied. Check the current execution environment and Docker socket permissions with docker info.")
        if "cannot connect" in detail or "connection refused" in detail or "no such file or directory" in detail:
            return fail("Docker daemon or context is unavailable. Check docker context show and docker info.")
        if "is not a docker command" in detail or "unknown command" in detail:
            return fail("Docker Compose is unavailable. Check docker compose version.")
        return fail(f"Docker Compose listing failed (exit {result.returncode}). Check docker compose version and docker info.")
    output = result.stdout.strip()
    if not output:
        return []
    try:
        rows = json.loads(output)
        if isinstance(rows, dict):
            rows = [rows]
    except ValueError:
        try:
            rows = [json.loads(line) for line in output.splitlines() if line.strip()]
        except ValueError:
            return fail("Docker Compose returned unreadable container metadata")
    verified = []
    for row in rows:
        cid = row.get("ID") or row.get("Id")
        service = row.get("Service")
        if not cid or service not in ("postgres", "api"):
            return fail("Docker Compose listed a container without an expected service identity")
        # Select only non-secret fields. In particular, never serialize .Config,
        # which includes Env. Serialize .State as JSON and handle optional Health
        # in Python because Docker's template map may omit that key entirely.
        template = ('{{.Id}}{{"\\n"}}{{json .Config.Labels}}{{"\\n"}}'
                    '{{json .HostConfig.PortBindings}}{{"\\n"}}{{json .Mounts}}'
                    '{{"\\n"}}{{json .NetworkSettings.Ports}}'
                    '{{"\\n"}}{{json .State}}')
        try:
            inspect = subprocess.run(["docker", "inspect", "--format", template, cid],
                capture_output=True, text=True, timeout=3, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return fail(f"container {cid}: Docker inspection is unavailable")
        if inspect.returncode != 0:
            return fail(f"container {cid}: Docker inspection failed (exit {inspect.returncode})")
        try:
            metadata_lines = inspect.stdout.rstrip("\n").splitlines()
            if len(metadata_lines) != 6:
                raise ValueError("unexpected field count")
            inspected_id = metadata_lines[0]
            labels, port_bindings, mounts, published, state = [json.loads(line) for line in metadata_lines[1:]]
        except (TypeError, ValueError):
            return fail(f"container {cid}: inspection metadata is incomplete or unreadable")
        if not inspected_id.startswith(cid):
            return fail(f"container {cid}: inspection returned a different container ID")
        if not isinstance(labels, dict) or not isinstance(state, dict):
            return fail(f"container {cid}: inspection metadata is incomplete or unreadable")
        if labels.get("com.docker.compose.project") != project:
            return fail(f"container {cid}: Compose project label does not match")
        if labels.get("com.docker.compose.service") != service:
            return fail(f"container {cid}: Compose service label does not match")
        try:
            working_dir = str(Path(labels.get("com.docker.compose.project.working_dir", "")).resolve())
            config_paths = [str(Path(value.strip()).resolve()) for value in labels.get("com.docker.compose.project.config_files", "").split(",") if value.strip()]
        except (OSError, RuntimeError):
            return fail(f"container {cid}: Compose source paths are invalid")
        if working_dir != str(Path(root).resolve()):
            return fail(f"container {cid}: Compose working directory is not the configured server checkout")
        expected_config = str(Path(compose).resolve())
        legacy_config = str((Path(root) / "docker-compose.yml").resolve())
        config_identity = "current"
        if config_paths != [expected_config]:
            legacy_hash_matches = False
            if (allow_legacy_postgres and service == "postgres" and config_paths == [legacy_config]):
                try:
                    # Compose hashes the resolved service, including its environment.
                    # Compare in memory and never print configuration values.
                    hashed = subprocess.run(
                        ["docker", "compose", "-p", project, "-f", str(compose),
                         "config", "--hash", "postgres"], cwd=root, capture_output=True,
                        text=True, timeout=5, check=False)
                    fields = hashed.stdout.strip().split()
                    legacy_hash_matches = (hashed.returncode == 0 and len(fields) == 2 and
                        fields[0] == "postgres" and len(fields[1]) == 64 and
                        labels.get("com.docker.compose.config-hash") == fields[1])
                except (OSError, subprocess.SubprocessError):
                    pass
            if legacy_hash_matches:
                config_identity = "recognized-legacy-postgres"
            elif config_paths == [legacy_config] and service == "postgres":
                return fail(f"container {cid}: legacy PostgreSQL Compose file differs in identity and its effective "
                            "configuration hash could not be matched to the local definition. Preserve it and "
                            "coordinate a restart with its owner if the configurations differ.")
            else:
                return fail(f"container {cid}: Compose config-file identity is not recognized for this service")
        if service == "api" and config_identity != "current":
            return fail(f"container {cid}: legacy Compose identity is supported only for borrowed PostgreSQL")
        if not all(isinstance(value, dict) for value in (port_bindings, published)) or not isinstance(mounts, list):
            return fail(f"container {cid}: port or volume metadata is unreadable")
        host_port, container_port = ((str(postgres_port), "5432/tcp") if service == "postgres"
                                     else (str(api_port), "3000/tcp"))
        binding = port_bindings.get(container_port) or []
        if len(binding) != 1 or binding[0].get("HostIp") != "127.0.0.1" or str(binding[0].get("HostPort")) != host_port:
            return fail(f"container {cid}: published port mapping is not the expected loopback port")
        running = state.get("Running") is True
        if running:
            active = published.get(container_port) or []
            if len(active) != 1 or active[0].get("HostIp") != "127.0.0.1" or str(active[0].get("HostPort")) != host_port:
                return fail(f"container {cid}: active published port does not match the expected loopback port")
        if service == "postgres":
            expected_volume = project + "_beerpassport-postgres-data"
            volume_ok = any(mount.get("Type") == "volume" and mount.get("Name") == expected_volume
                            and mount.get("Destination") == "/var/lib/postgresql/data" for mount in mounts)
            if not volume_ok:
                return fail(f"container {cid}: PostgreSQL is not using the expected persistent volume")
        health = state.get("Health", {}).get("Status", "none") if isinstance(state.get("Health", {}), dict) else "none"
        verified.append({"id": inspected_id, "service": service, "running": running,
                         "health": health, "config_identity": config_identity})
    return sorted(verified, key=lambda row: (row["service"], row["id"]))


def _compose_healthy(snapshot):
    return (snapshot is not None and {row["service"] for row in snapshot} == {"postgres", "api"}
            and all(row["running"] for row in snapshot)
            and next(row for row in snapshot if row["service"] == "postgres").get("health") == "healthy"
            and next(row for row in snapshot if row["service"] == "api").get("health", "none") in ("healthy", "none"))


def _compose_health_problem(snapshot):
    if snapshot is None:
        return "container metadata could not be verified"
    by_service = {row["service"]: row for row in snapshot}
    for service in ("postgres", "api"):
        row = by_service.get(service)
        if row is None:
            return f"the {service} container is missing"
        if not row.get("running"):
            return f"the {service} container is not running"
        health = row.get("health", "none")
        if service == "postgres" and health != "healthy":
            return f"the PostgreSQL health check is {health}"
        if service == "api" and health not in ("healthy", "none"):
            return f"the API health check is {health}"
    return "the required service set is incomplete"


def _status_explanation(roots):
    """Human guidance; the existing JSON lines remain available on stdout."""
    print("\nFrank simulator readiness (local checks only):", file=sys.stderr)
    print("  Checkout and lease records are in the JSON output; a lease does not prove a service is running.", file=sys.stderr)
    mobile = _read_lease("mobile") or {}
    pid = mobile.get("manager_pid")
    if isinstance(pid, int) and pid > 1:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            print("  Mobile lease: recorded manager is absent; the lease is preserved. Inspect manual orphan reconciliation before restarting that mobile service.", file=sys.stderr)
        except (PermissionError, OSError):
            print("  Mobile lease: manager process could not be verified; preserve the lease.", file=sys.stderr)
        else:
            print("  Mobile lease: recorded PID exists, but the manager's ownership has not been verified.", file=sys.stderr)
    runtime = _shared_runtime(roots["server"])
    projects = (runtime["project"], f"beerpassport-frank-{os.getuid()}")
    healthy = []
    unknown = False
    for project in projects:
        diagnostics = []
        snapshot = _compose_snapshot(roots["server"], runtime["compose"], project,
                                     allow_legacy_postgres=True, diagnostics=diagnostics,
                                     postgres_port=runtime["postgres_port"], api_port=runtime["api_port"])
        if _compose_healthy(snapshot):
            healthy.append(project)
            print(f"  {project}: containers and PostgreSQL health verified; API health endpoint not checked.", file=sys.stderr)
        elif snapshot is None:
            unknown = True
            print(f"  {project}: could not verify containers ({diagnostics[0] if diagnostics else 'inspection unavailable'}).", file=sys.stderr)
        elif snapshot:
            print(f"  {project}: {_compose_health_problem(snapshot)}.", file=sys.stderr)
        else:
            print(f"  {project}: no containers found.", file=sys.stderr)
    auth = auth_ready()
    print(f"  Auth Emulator: {'configuration verified' if auth else 'not verified'}.", file=sys.stderr)
    peer = None
    try:
        peer = _peer_shared_snapshot(roots["server"])
    except ValueError as error:
        unknown = True
        print(f"  Peer ownership: {error}.", file=sys.stderr)
    if peer:
        recorded = peer[0]["identity"]
        current = _identity(roots["server"], "shared", "normal") or {}
        print(f"  Shared stack: verified peer record, container IDs and API health; recorded backend revision {recorded.get('revision', 'unknown')}.", file=sys.stderr)
        if recorded.get("revision") != current.get("revision"):
            print("  Backend checkout changed since that record; the running image may differ. It is not rebuilt automatically.", file=sys.stderr)
    local = _read_lease("shared")
    usable = bool(peer) or runtime["project"] in healthy
    if local:
        current = _identity(roots["server"], "shared", "normal") or {}
        saved = local.get("identity", {}) if isinstance(local, dict) else {}
        saved = saved if isinstance(saved, dict) else {}
        usable = (bool(current) and not local.get("_invalid") and local.get("state") not in ("stopping", "stopped")
                  and all(saved.get(k) == current.get(k) for k in ("root", "revision", "device", "inode"))
                  and _compose_healthy(_owned_compose_snapshot(roots["server"], saved)))
    if healthy and not usable:
        print("  Action: inspect the local shared-service record; the launcher cannot safely borrow the verified containers yet.", file=sys.stderr)
    fixture = auth and bool(healthy) and franksim.account_ready(sys.modules[__name__], roots)
    if auth and healthy:
        print(f"  Riley fixture: {'account and profile verified' if fixture else 'not verified'}.", file=sys.stderr)
    if not auth:
        print("  Action: inspect Auth Emulator and its local account export before launching.", file=sys.stderr)
    if unknown or not healthy:
        print("  Action: inspect Docker and service ownership; preserve unverified services.", file=sys.stderr)
    if auth and healthy and not fixture:
        print("  Action: inspect Riley's local account and profile; do not run the broad fixture seeder without required approval.", file=sys.stderr)
    devices = _paired_ios_status()
    frank_devices = [row for row in devices if row.get("owner") == "frank"]
    uncertain = any(row.get("state") in ("unknown", "stale") for row in devices)
    if uncertain:
        print("  Action: inspect uncertain simulator ownership records; preserve the devices and records.", file=sys.stderr)
    if frank_devices:
        lease = _read_lease("franksim") or {}
        local_device = lease.get("identity", {}).get("simulator_udid")
        if any(row.get("state") == "live" and row.get("device") == local_device for row in frank_devices):
            print("  Frank session: a live device lease is recorded here; use ./bp franksim status or ./bp franksim stop.", file=sys.stderr)
        else:
            print("  Action: a Frank device lease is recorded elsewhere or is stale; inspect its owning worktree before launching.", file=sys.stderr)
    if auth and healthy and fixture and usable and not unknown and not uncertain and not frank_devices:
        print("  Launch readiness: local services and Riley are ready to try ./bp franksim.", file=sys.stderr)
    else:
        print("  Launch readiness: not a fresh-launch recommendation; follow the actions above.", file=sys.stderr)
    print("  Release fetch, simulator availability, Metro compatibility and app sign-in are checked at launch.", file=sys.stderr)
    print("  Remote branch and pull requests were not checked. Do not stop services until their owners and borrowers are verified.", file=sys.stderr)


def _wait_compose_ready(root, compose, project, timeout=30, postgres_port=54329, api_port=3000):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        last = _compose_snapshot(root, compose, project, postgres_port=postgres_port, api_port=api_port)
        if _compose_healthy(last) and all(_port_state(p) == "busy" for p in (postgres_port, api_port)):
            return last
        time.sleep(.25)
    return None


def _stop_compose_ids(root, container_ids, timeout=15):
    try:
        return subprocess.run(["docker", "stop", *container_ids], cwd=root,
                              capture_output=True, text=True, timeout=timeout, check=False).returncode
    except subprocess.TimeoutExpired:
        print("bp: exact owned containers did not stop within 15 seconds; preserving lease", file=sys.stderr)
        return 124
    except OSError as error:
        print(f"bp: cannot stop exact owned containers: {error}", file=sys.stderr)
        return 126


def _owned_compose_snapshot(root, identity, diagnostics=None):
    runtime = _shared_runtime(root)
    snapshot = _compose_snapshot(root, Path(root) / "docker-compose.local.yml",
                                 identity.get("compose_project", ""), diagnostics=diagnostics,
                                 postgres_port=identity.get("postgres_port", runtime["postgres_port"]),
                                 api_port=identity.get("api_port", runtime["api_port"]))
    if snapshot is None:
        return None
    recorded = identity.get("containers")
    if not recorded or sorted(recorded) != sorted(row["id"] for row in snapshot):
        return None
    return snapshot


def _peer_shared_snapshot(root):
    """Find a live stack recorded by another hub worktree, without adopting it."""
    runtime = _shared_runtime(root)
    directories = [COMMON_GIT_DIR]
    try:
        worktrees = COMMON_GIT_DIR / "worktrees"
        if worktrees.exists():
            directories.extend(worktrees.iterdir())
        current = _identity(root, "shared", "normal")
        if not current:
            return None
        candidates = []
        for directory in directories:
            if directory == GIT_DIR or directory.is_symlink() or not directory.is_dir():
                continue
            path = directory / "bp-runs" / "shared.json"
            if not path.exists():
                continue
            if path.is_symlink():
                raise ValueError("unsafe peer shared lease")
            record = json.loads(path.read_text())
            if not isinstance(record, dict) or not isinstance(record.get("identity"), dict):
                raise ValueError("invalid peer shared lease")
            identity = record.get("identity", {})
            if not record.get("created") or record.get("state") in ("stopped", "stopping"):
                continue
            if any(identity.get(key) != current.get(key) for key in ("root", "inode")):
                continue
            # Borrow only. A remount must also pass Git registration and ancestry.
            if (identity.get("device") != current.get("device")
                    and not bp_resources.checkout_continuity(root, root, identity, current)):
                continue
            if (identity.get("compose_project") not in (runtime["project"], f"beerpassport-frank-{os.getuid()}")
                    or identity.get("postgres_port", identity.get("port")) != runtime["postgres_port"]
                    or identity.get("api_port") != runtime["api_port"]):
                continue
            snapshot = _owned_compose_snapshot(root, identity)
            if _compose_healthy(snapshot) and _api_healthy(runtime["api_port"]):
                candidates.append((record, snapshot))
        if len(candidates) > 1:
            raise ValueError("multiple peer shared leases match; preserve them for inspection")
        return candidates[0] if candidates else None
    except (OSError, ValueError, TypeError) as error:
        raise ValueError(f"cannot safely inspect peer shared leases: {error}") from error


def _api_healthy(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
            return response.status == 200
    except (OSError, ValueError):
        return False


def _pid_exists(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def _open_component_guard(component):
    LOCKS.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(str(LOCKS / f"{component}.service.lock"), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except BlockingIOError:
        os.close(fd)
        return None


def _write_guard_owner(fd, owner):
    os.ftruncate(fd, 0)
    os.lseek(fd, 0, os.SEEK_SET)
    os.write(fd, json.dumps(owner).encode())
    os.fsync(fd)


def _guard_owner(component):
    try:
        return json.loads((LOCKS / f"{component}.service.lock").read_text())
    except (OSError, ValueError):
        return None


def _stop_wrapper_owned_group(proc):
    """Signal only the session created by this exact live Popen object."""
    if proc.poll() is not None:
        return False
    try:
        if os.getpgid(proc.pid) != proc.pid:
            return False
        os.killpg(proc.pid, signal.SIGTERM)
        return True
    except OSError:
        return False


def _auth_command(firebase, export, recovery, project="beerpassport-b31d8", config="firebase.json"):
    command = [str(firebase), "emulators:start", "--only", "auth", "--project", project, "--config", str(config)]
    metadata = export / "firebase-export-metadata.json"
    if recovery and not metadata.is_file():
        raise ValueError("Recovery export metadata is missing")
    if metadata.is_file():
        command.extend(["--import", str(export)])
    if recovery:
        command.extend(["--export-on-exit", str(export)])
    return command


def _drain_auth_output(stream, diagnostics, on_ready=None):
    """Discard Firebase output after classifying known startup failures."""
    try:
        for line in iter(lambda: stream.readline(4096), b""):
            text = line.lower()
            if on_ready and b"all emulators ready!" in text:
                try:
                    on_ready()
                except (OSError, ValueError):
                    pass
                on_ready = None
            for marker, category in ((b"address already in use", "address in use"),
                                     (b"eaddrinuse", "address in use"),
                                     (b"import", "import failed"),
                                     (b"firebase.json", "config failed"),
                                     (b"cannot find module", "dependency missing")):
                if marker in text and (category == "address in use" or b"error" in text or b"failed" in text):
                    if not diagnostics:
                        diagnostics.append(category)
                    break
    finally:
        stream.close()


def _stop_auth_exporter(proc):
    """Signal the verified Firebase CLI first so it can export its children."""
    try:
        if proc.poll() is not None or os.getpgid(proc.pid) != proc.pid:
            return False
        proc.send_signal(signal.SIGINT)
        return True
    except OSError:
        return False


@contextlib.contextmanager
def _component_lock(component):
    """Serialize lifecycle admission and mutation across all components."""
    LOCKS.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(str(LOCKS / "lifecycle.lock"), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("another bp command is managing this component") from error
        yield
    finally:
        os.close(fd)


def _service_up(component, roots, mode="normal", launch=None, on_started=None, shared_project=None, auth_import=None, auth_detached=False, auth_status=None, reuse_only=False, approved_shared=None):
    if component == "shared":
        root = roots["server"]
        runtime = _shared_runtime(root)
        compose, project = runtime["compose"], runtime["project"]
        existing = _read_lease("shared")
        isolated_project = f"beerpassport-frank-{os.getuid()}"
        if shared_project is not None and shared_project != isolated_project:
            raise ValueError("Unrecognized isolated Compose project")
        if shared_project or (existing and existing.get("identity", {}).get("compose_project") == isolated_project):
            project = isolated_project
        port, api_port = runtime["postgres_port"], runtime["api_port"]
        repo = "server"
        script = None
    elif component == "mobile":
        root, port, repo = roots["mobile"], None, "mobile"
        script = "ios:simulator:test" if mode == "synthetic" else "ios:simulator"
    elif component == "admin":
        root, port, repo, script = roots["admin"], None, "admin", None
    elif component == "auth":
        root, port, repo, script = roots["mobile"], None, "mobile", None
    elif component == "franksim" and launch:
        root, port, repo, script = launch["root"], None, "mobile", None
    else:
        return 2
    if not root.is_dir():
        print(f"bp: {repo} checkout not found: {root} (set {ENV_KEYS[repo]})", file=sys.stderr)
        return 2
    state, origin = probe(root, "git", "--no-optional-locks", "remote", "get-url", "origin")
    expected = "FrankPizz10/" + PROJECTS[repo][1]
    if state != "ok" or not is_expected_origin(origin, expected):
        print(f"bp: cannot verify the configured {repo} checkout at {root}; preserving services", file=sys.stderr)
        return 2
    if component == "shared":
        if not compose.is_file():
            print(f"bp: local server Compose file missing: {compose}", file=sys.stderr)
            return 2
    if component == "mobile" and mode == "synthetic":
        print("bp: synthetic authenticated mode is explicit; normal mode is unchanged")
    identity = _identity(root, component, mode)
    if identity is None:
        return 2
    if launch:
        identity.update(launch["identity"])
    proc = None
    service_guard = None
    run_id = _run_id()
    listener = None
    socket_dir = None
    try:
        with (_service_admission() if component in ("auth", "mobile", "admin") else contextlib.nullcontext()), _component_lock(component):
            pending_auth = COMMON_GIT_DIR / "bp-auth-pending.json"
            if component in ("mobile", "admin") and (pending_auth.exists() or pending_auth.is_symlink()):
                print("bp: pending Auth recovery; inspect ./bp fix resume auth --plan", file=sys.stderr)
                return 3
            if component == "admin" and any(_port_state(p) != "busy" for p in (54329, 9099)):
                print("bp: admin requires PostgreSQL and Auth Emulator listeners; run 'bp services' for bounded checks", file=sys.stderr)
                return 3
            lease = _read_lease(component)
            if lease and lease.get("state") == "stopping":
                print(f"bp: {component} shutdown is in progress; preserving state", file=sys.stderr)
                return 3
            if component == "auth" and not auth_import and (pending_auth.exists() or pending_auth.is_symlink()):
                print("bp: pending Auth recovery; inspect ./bp fix resume auth --plan", file=sys.stderr)
                return 3
            if component == "auth" and auth_ready():
                print("bp: verified local Auth Emulator is available; borrowing it")
                return 0
            if component == "auth" and _port_state(9099) != "free":
                print("bp: Auth Emulator listener is incompatible or unverifiable; preserving it", file=sys.stderr)
                return 3
            if component == "shared" and lease and lease.get("state") == "stopping":
                print("bp: shared shutdown is in progress; preserving state", file=sys.stderr)
                return 3
            if component in ("mobile", "admin"):
                shared_lease = _read_lease("shared")
                if shared_lease and shared_lease.get("state") == "stopping":
                    print("bp: shared service shutdown is in progress; preserving state", file=sys.stderr)
                    return 3
            if component == "shared":
                if approved_shared is not None:
                    action = approved_shared["action"]
                    expected_leases = approved_shared["leases"]
                    if ([lease] if lease else []) != expected_leases:
                        print("bp: shared ownership changed after approval", file=sys.stderr)
                        return 3
                    if action == "reuse" and not lease:
                        peer = _peer_shared_snapshot(root)
                        if peer:
                            peer_identity, peer_rows = peer[0]["identity"], peer[1]
                            peer_project = peer_identity["compose_project"]
                            approved = next((s for s in approved_shared["evidence"]
                                             if s["project"] == peer_project), None)
                            if (approved and approved.get("reusable")
                                    and approved.get("containers") == peer_rows):
                                return 0
                            print("bp: peer shared stack changed after approval", file=sys.stderr)
                            return 3
                    expected = next((s for s in approved_shared["evidence"] if s["project"] == project), None)
                    actual = _compose_snapshot(root, compose, project, allow_legacy_postgres=True,
                                               postgres_port=port, api_port=api_port)
                    if (expected is None or actual is None or expected.get("containers") != actual
                            or action not in ("start", "restart", "reuse")
                            or (action == "start" and (lease or actual))
                            or (action == "restart" and not lease)
                            or (action == "reuse" and not _compose_healthy(actual))):
                        print("bp: shared state differs from approved action", file=sys.stderr)
                        return 3
                    if action == "reuse":
                        return 0 if _api_healthy(api_port) else 3
                if reuse_only:
                    snapshot = _compose_snapshot(root, compose, project, allow_legacy_postgres=True,
                                                 postgres_port=port, api_port=api_port)
                    if (lease or not _compose_healthy(snapshot) or not _api_healthy(api_port)
                            or any(_port_state(p) != "busy" for p in (port, api_port))):
                        print("bp: shared stack changed or is not reusable; no build or restart performed", file=sys.stderr)
                        return 3
                    print("bp: verified healthy shared services are borrowed; no shutdown ownership claimed")
                    return 0
                if not lease and all(_port_state(p) == "busy" for p in (port, api_port)):
                    try:
                        peer = _peer_shared_snapshot(root)
                    except ValueError as error:
                        print(f"bp: {error}; preserving services", file=sys.stderr)
                        return 3
                    if peer:
                        recorded, _ = peer
                        revision = recorded["identity"].get("revision", "unknown")
                        print(f"bp: borrowing verified peer containers (recorded backend revision {revision}); no shutdown ownership claimed")
                        if revision != identity.get("revision"):
                            print("bp: backend checkout revision has changed; the running image may differ from the checkout")
                        return 0
                snapshot_diagnostics = []
                snapshot = _compose_snapshot(root, compose, project,
                                             allow_legacy_postgres=True,
                                             diagnostics=snapshot_diagnostics,
                                             postgres_port=port, api_port=api_port)
                if lease:
                    owned = _owned_compose_snapshot(root, lease.get("identity", {}))
                    if any(lease.get("identity", {}).get(k) != identity.get(k)
                           for k in ("root", "revision", "device", "inode")):
                        print("bp: shared lease belongs to another checkout; preserving it", file=sys.stderr)
                        return 3
                    if (owned and (lease.get("identity", {}).get("compose_project") != project
                                   or lease.get("identity", {}).get("port", port) != port
                                   or lease.get("identity", {}).get("api_port", api_port) != api_port)):
                        print("bp: owned shared stack settings changed; preserving recorded containers", file=sys.stderr)
                        return 3
                    if owned and _compose_healthy(owned) and all(_port_state(p) == "busy" for p in (port, api_port)):
                        print("bp: verified owned shared containers; reusing them")
                        return 0
                    if (owned and all(not row["running"] for row in owned)
                            and all(_port_state(p) == "free" for p in (port, api_port))):
                        command = ["docker", "compose", "-p", project, "-f", str(compose),
                                   "up", "--no-recreate", "-d", "postgres", "api"]
                        result = execute(command, root)
                        if result:
                            return result
                        restarted = _wait_compose_ready(root, compose, project,
                                                        postgres_port=port, api_port=api_port)
                        if (not _compose_healthy(restarted)
                                or sorted(row["id"] for row in restarted)
                                != sorted(row["id"] for row in owned)):
                            print("bp: verified owned containers did not become ready after restart; preserving lease", file=sys.stderr)
                            return 3
                        identity.update({"compose_project": project, "port": port,
                                         "postgres_port": port,
                                         "api_port": api_port,
                                         "containers": [row["id"] for row in restarted]})
                        _write_lease(component, {**lease, "identity": identity, "state": "running"})
                        print("bp: restarted exact previously owned Compose containers")
                        return 0
                    if snapshot == []:
                        _lease_path(component).unlink(missing_ok=True)
                    else:
                        print("bp: shared lease and live container IDs disagree; preserving both", file=sys.stderr)
                        return 3
                if _port_state(port) == "busy":
                    if (_compose_healthy(snapshot) and _api_healthy(api_port) and
                            all(_port_state(p) == "busy" for p in (port, api_port))):
                        print("bp: verified healthy Compose project is borrowed; reusing without shutdown ownership")
                        return 0
                    reason = (snapshot_diagnostics[0] if snapshot_diagnostics
                              else _compose_health_problem(snapshot))
                    print(f"bp: shared service verification failed: {reason}; preserving it", file=sys.stderr)
                    return 3
                if snapshot is None:
                    reason = snapshot_diagnostics[0] if snapshot_diagnostics else "inspection returned no result"
                    print(f"bp: Docker Compose ownership inspection failed: {reason}; preserving all services", file=sys.stderr)
                    return 3
                if snapshot:
                    print("bp: Compose project has unleased containers; preserving them", file=sys.stderr)
                    return 3
                if project == f"beerpassport-frank-{os.getuid()}":
                    volumes = subprocess.run(["docker", "volume", "ls", "--format", "{{.Name}}"],
                                             capture_output=True, text=True, timeout=5)
                    if volumes.returncode or project + "_beerpassport-postgres-data" in volumes.stdout.splitlines():
                        print("bp: isolated volume ownership is uncertain; preserving it", file=sys.stderr)
                        return 3
                command = ["docker", "compose", "-p", project, "-f", str(compose), "up", "-d", "postgres", "api"]
                try:
                    env = bp_provenance.build_environment(root)
                    result = execute(command, root, env=env)
                except (ValueError, OSError) as error:
                    print(f"bp: {error}; no services started", file=sys.stderr)
                    return 3
                if result:
                    return result
                snapshot = _wait_compose_ready(root, compose, project,
                                               postgres_port=port, api_port=api_port)
                if not _compose_healthy(snapshot):
                    print("bp: Compose readiness timed out or ownership could not be verified; no lease claimed", file=sys.stderr)
                    return 3
                identity.update({"compose_project": project, "port": port,
                                 "postgres_port": port, "api_port": api_port,
                                 "containers": [row["id"] for row in snapshot]})
                try:
                    resource = bp_resources.configuration(root, component, identity)
                except (ValueError, OSError, KeyError, TypeError):
                    resource = None
                _write_lease(component, {"run_id": _run_id(), "identity": identity, "created": True,
                                         "resource_evidence": resource})
                return 0
            service_guard = _open_component_guard(component)
            if service_guard is None:
                owner = _guard_owner(component)
                if (lease and lease.get("created") and owner
                        and owner.get("manager_pid") == lease.get("manager_pid")
                        and owner.get("run_id") == lease.get("run_id")
                        and _pid_exists(lease.get("manager_pid"))):
                    recorded = lease.get("identity", {})
                    keys = ("root", "revision", "device", "inode", "mode",
                            "simulator_owner", "simulator_udid", "simulator_name",
                            "metro_port", "account")
                    if all(recorded.get(key) == identity.get(key) for key in keys):
                        print(f"bp: verified active {component} manager lock; reusing its launcher")
                        return 0
                    print(f"bp: active {component} session belongs to a different checkout, revision or mode; preserving it", file=sys.stderr)
                    return 3
                print(f"bp: {component} manager lock is held without a valid lease; preserving it", file=sys.stderr)
                return 3
            if lease:
                print(f"bp: {component} ownership is stale; inspect and reconcile manually before restarting", file=sys.stderr)
                return 3
            _write_lease(component, {"run_id": run_id, "identity": identity,
                                     "state": "starting", "created": True,
                                     "started": int(time.time())})
            # A private, unguessable directory keeps the Unix socket path short
            # enough for macOS while restricting access to this user.
            socket_dir = Path(tempfile.mkdtemp(prefix="bp-sock-"))
            socket_path = socket_dir / "control"
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            listener.bind(str(socket_path))
            os.chmod(socket_path, 0o600)
            listener.listen(4)
            listener.settimeout(.1)
            session = secrets.token_hex(32)
            env = None
            recovery_export = None
            if component == "franksim":
                command, env = launch["command"], launch["env"]
            elif component == "auth":
                try:
                    directory, *_ = runtime_bin(root)
                except (ValueError, OSError) as error:
                    print(f"bp: Auth runtime unavailable: {error}", file=sys.stderr)
                    os.close(service_guard)
                    service_guard = None
                    _lease_path(component).unlink(missing_ok=True)
                    listener.close()
                    shutil.rmtree(socket_dir)
                    return 2
                env = dict(os.environ, PATH=str(directory) + os.pathsep + os.environ.get("PATH", ""))
                if auth_detached:
                    env["NO_COLOR"] = "1"
                firebase = root / "node_modules/.bin/firebase"
                if not firebase.is_file():
                    firebase = frank_checkout(roots) / "node_modules/.bin/firebase"
                if __package__:
                    from scripts import bp_auth_recovery
                else:
                    import bp_auth_recovery
                try:
                    recovery_export = Path(auth_import) if auth_import else bp_auth_recovery.recovery_import(sys.modules[__name__])
                    export = recovery_export or root / ".firebase/auth-emulator-data"
                    command = _auth_command(firebase, export, bool(recovery_export))
                except ValueError as error:
                    os.close(service_guard)
                    service_guard = None
                    _lease_path(component).unlink(missing_ok=True)
                    listener.close()
                    shutil.rmtree(socket_dir)
                    print(f"bp: {error}; Auth was not started", file=sys.stderr)
                    return 3
            else:
                command = (["npm", "run", "--silent", script] if component == "mobile"
                           else ["bash", "scripts/dev-local.sh"])
            try:
                proc = subprocess.Popen(command, cwd=root, env=env, start_new_session=True,
                                        **({"stdout": subprocess.PIPE, "stderr": subprocess.STDOUT}
                                           if component == "auth" and auth_detached else {}))
            except OSError as error:
                current = _read_lease(component)
                if current and current.get("run_id") == run_id:
                    _lease_path(component).unlink(missing_ok=True)
                listener.close()
                shutil.rmtree(socket_dir)
                os.close(service_guard)
                service_guard = None
                print(f"bp: cannot start {component}: {error}", file=sys.stderr)
                return 126
            auth_diagnostic = []
            auth_thread = None
            if component == "auth" and auth_detached:
                def report_auth_ready():
                    if auth_status:
                        from importlib import import_module
                        module = import_module(".bp_auth_recovery", __package__) if __package__ else import_module("bp_auth_recovery")
                        module._write_private(Path(auth_status), dict(ready=True, manager_pid=os.getpid()))
                auth_thread = threading.Thread(target=_drain_auth_output,
                    args=(proc.stdout, auth_diagnostic, report_auth_ready), daemon=True)
                auth_thread.start()
            _write_guard_owner(service_guard, {"manager_pid": os.getpid(), "run_id": run_id})
            try:
                resource = bp_resources.configuration(root, component, identity, command)
                resource["child"] = bp_resources.child_identity(proc.pid)
            except (ValueError, OSError, KeyError, TypeError):
                resource = None
            _write_lease(component, {"run_id": run_id, "identity": identity, "resource_evidence": resource,
                                     "state": "running", "manager_pid": os.getpid(),
                                     "socket": str(socket_path), "session": session,
                                     "created": True, "started": int(time.time())})
            if on_started:
                on_started()
    except RuntimeError as error:
        if service_guard is not None:
            os.close(service_guard)
        print(f"bp: {error}", file=sys.stderr)
        return 3
    except OSError as error:
        if listener is not None:
            listener.close()
        if socket_dir is not None:
            shutil.rmtree(socket_dir, ignore_errors=True)
        if proc is not None:
            _stop_wrapper_owned_group(proc)
            proc.wait()
        if service_guard is not None:
            os.close(service_guard)
        print(f"bp: local service operation failed: {error}", file=sys.stderr)
        return 126
    if not proc:
        return 0

    if component == "franksim":
        threading.Thread(target=_apply_frank_text_size, args=(proc, identity), daemon=True).start()

    stop_requested = False
    owned_stop = False

    def stop_managed_process():
        if component == "auth" and recovery_export:
            # Let Firebase export before it shuts down its emulator children.
            return _stop_auth_exporter(proc)
        return _stop_wrapper_owned_group(proc)

    def request_local_stop(_signum, _frame):
        nonlocal stop_requested
        stop_requested = True

    old_handler = signal.signal(signal.SIGTERM, request_local_stop)
    # A closed terminal can send SIGHUP while the child lives in its own session.
    old_hup = signal.signal(signal.SIGHUP, request_local_stop) if not auth_detached else None
    try:
        try:
            while proc.poll() is None:
                if stop_requested:
                    owned_stop = stop_managed_process() or owned_stop
                    stop_requested = False
                try:
                    connection, _ = listener.accept()
                except socket.timeout:
                    continue
                with connection:
                    connection.settimeout(.5)
                    try:
                        request = json.loads(connection.recv(4096).decode())
                        with _component_lock(component):
                            current = _read_lease(component)
                            owner = _guard_owner(component)
                            valid = (isinstance(request, dict) and current
                                     and current.get("run_id") == run_id
                                     and current.get("session") == session
                                     and current.get("socket") == str(socket_path)
                                     and current.get("identity") == identity
                                     and owner == {"manager_pid": os.getpid(), "run_id": run_id}
                                     and request == {"run_id": run_id, "session": session})
                            if component == "mobile" and _read_lease("admin"):
                                valid = False
                            stopped = bool(valid and stop_managed_process())
                            owned_stop = owned_stop or stopped
                        connection.sendall(b"ok\n" if stopped else b"denied\n")
                    except (OSError, ValueError, UnicodeError, RuntimeError):
                        pass
            if owned_stop:
                return 0
            if component == "franksim":
                print(f"bp: Frank launcher exited unexpectedly (status {proc.returncode})", file=sys.stderr)
                return proc.returncode or 3
            if component == "auth" and auth_detached and not owned_stop:
                if auth_thread:
                    auth_thread.join(timeout=1)
                print("bp: Auth startup: " + (auth_diagnostic[0] if auth_diagnostic else "process exited"),
                      file=sys.stderr)
            return proc.returncode
        except KeyboardInterrupt:
            stop_managed_process()
            proc.wait()
            return 130
    finally:
        signal.signal(signal.SIGTERM, old_handler)
        if old_hup is not None:
            signal.signal(signal.SIGHUP, old_hup)
        listener.close()
        shutil.rmtree(socket_dir, ignore_errors=True)
        try:
            with _component_lock(component):
                lease = _read_lease(component)
                if lease and lease.get("run_id") == run_id and lease.get("session") == session:
                    _lease_path(component).unlink(missing_ok=True)
        except (RuntimeError, OSError):
            pass  # Preserve uncertain ownership for manual reconciliation.
        if service_guard is not None:
            os.close(service_guard)


def _service_down_owned(component, roots):
    if component == "mobile":
        lease = _read_lease(component)
        if lease is None:
            print("bp: no owned mobile service recorded; nothing stopped")
            return 0
        if lease and lease.get("identity", {}).get("simulator_owner") in ("frank", "codex"):
            # Paired launchers borrow shared services and stop only their own Metro.
            return _service_down_owned_locked(component, roots)
    if component in ("shared", "mobile", "auth"):
        try:
            with _paired_ios_guard(include_legacy=component in ("shared", "auth")):
                if component in ("shared", "auth"):
                    return _service_down_owned_locked(component, roots)
        except (OSError, RuntimeError) as error:
            print(f"bp: {error}; preserving {component} services", file=sys.stderr)
            return 3
    return _service_down_owned_locked(component, roots)


def _service_down_owned_locked(component, roots):
    try:
        with _component_lock(component):
            lease = _read_lease(component)
            if lease and lease.get("_invalid"):
                print(f"bp: {component} ownership record is inaccessible or invalid; preserving it", file=sys.stderr)
                return 3
            if not lease or not lease.get("created"):
                print(f"bp: no owned {component} service recorded; nothing stopped")
                return 0
            if component == "shared" and lease.get("state") == "stopping":
                print("bp: shared shutdown is already in progress; preserving ownership", file=sys.stderr)
                return 3
            identity = lease.get("identity", {})
            root = (frank_checkout(roots) if component == "franksim" else
                    roots["mobile"] if component == "auth" else roots.get(component, roots["server"]))
            current = _identity(root, component, identity.get("mode", "normal"))
            keys = ("root", "revision", "device", "inode") if component == "shared" else ("root", "device", "inode")
            if not current or any(current.get(k) != identity.get(k) for k in keys):
                print(f"bp: {component} ownership identity changed; preserving service", file=sys.stderr)
                return 3
            if component != "shared":
                if component == "auth" and any(_read_lease(name) for name in ("mobile", "admin", "franksim")):
                    print("bp: Auth Emulator may have active borrowers; preserving it", file=sys.stderr)
                    return 3
                if component == "mobile" and _read_lease("admin"):
                    print("bp: admin may depend on the mobile-owned Auth Emulator; stop admin first", file=sys.stderr)
                    return 3
                guard = _open_component_guard(component)
                if guard is not None:
                    os.close(guard)
                    print(f"bp: {component} ownership is stale; launcher may remain active. Inspect and reconcile manually", file=sys.stderr)
                    return 3
                owner = _guard_owner(component)
                if (not owner or owner.get("run_id") != lease.get("run_id") or owner.get("manager_pid") != lease.get("manager_pid")
                        or not isinstance(lease.get("session"), str) or not isinstance(lease.get("socket"), str)):
                    print(f"bp: {component} manager ownership does not match lease; preserving it", file=sys.stderr)
                    return 3
                request = {"run_id": lease["run_id"], "session": lease["session"]}
                socket_path = lease["socket"]
                if component == "auth":
                    _write_lease(component, {**lease, "state": "stopping"})
            else:
                borrowers = [name for name in ("mobile", "admin", "franksim", "auth") if _read_lease(name)]
                if borrowers:
                    print(f"bp: shared service has recorded active borrowers ({', '.join(borrowers)}); preserving it", file=sys.stderr)
                    return 3
                snapshot = _owned_compose_snapshot(root, identity)
                if snapshot is None:
                    print("bp: exact owned Compose container set could not be verified; preserving it", file=sys.stderr)
                    return 3
                _write_lease("shared", {**lease, "state": "stopping"})
                running_ids = [row["id"] for row in snapshot if row["running"]]
        if component == "shared":
            if running_ids and _stop_compose_ids(root, running_ids):
                return 3
            with _component_lock(component):
                stopped = _owned_compose_snapshot(root, identity)
                current = _read_lease(component)
                if stopped is None or any(row["running"] for row in stopped) or not current or current.get("run_id") != lease.get("run_id") or current.get("state") != "stopping":
                    print("bp: stopped Compose container set could not be reverified; preserving ownership lease", file=sys.stderr)
                    return 3
                _write_lease(component, {**lease, "state": "stopped"})
                return 0
        # Never wait for IPC or manager exit while holding the lifecycle lock.
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                client.settimeout(2)
                client.connect(socket_path)
                client.sendall(json.dumps(request).encode())
                if client.recv(32) != b"ok\n":
                    raise OSError("manager rejected shutdown")
            deadline = time.monotonic() + (75 if component == "auth" else 20 if component == "franksim" else 5)
            while time.monotonic() < deadline:
                guard = _open_component_guard(component)
                if guard is not None:
                    os.close(guard)
                    if _read_lease(component) is None:
                        return 0
                    break
                time.sleep(.05)
            raise OSError("manager did not release ownership cleanly")
        except (OSError, ValueError) as error:
            print(f"bp: cannot complete owned shutdown: {error}; preserving ownership", file=sys.stderr)
            return 3
    except RuntimeError as error:
        print(f"bp: {error}", file=sys.stderr)
        return 3


def roots_from_env(env=None):
    env = os.environ if env is None else env
    return {name: Path(env.get(ENV_KEYS[name], path)).expanduser().resolve()
            for name, path in DEFAULTS.items()}


def execute(argv, cwd, env=None):
    try:
        return subprocess.run(argv, cwd=cwd, env=env, check=False).returncode
    except FileNotFoundError:
        print(f"bp: required command unavailable: {argv[0]}", file=sys.stderr)
        return 127
    except OSError as error:
        print(f"bp: cannot run {argv[0]} in {cwd}: {error}", file=sys.stderr)
        return 126


def validate_repo(roots, repo):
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
    return 0


def run_repo(roots, repo, args):
    result = validate_repo(roots, repo)
    return result or execute(args, roots[repo])


def runtime_bin(root):
    """Resolve a numeric .nvmrc pin and npm pin from one Node installation."""
    pinfile = root / ".nvmrc"
    if not pinfile.is_file():
        raise ValueError("repository has no .nvmrc runtime pin")
    pin = pinfile.read_text().strip().removeprefix("v")
    if not pin or any(not part.isdigit() for part in pin.split(".")) or len(pin.split(".")) > 3:
        raise ValueError(f"unsupported .nvmrc pin: {pin!r}")
    npm_pin = None
    manifest = root / "package.json"
    if manifest.is_file():
        package_manager = json.loads(manifest.read_text()).get("packageManager", "")
        if package_manager.startswith("npm@"):
            npm_pin = package_manager[4:]
    candidates = []
    current = shutil.which("node")
    if current:
        node = Path(current).resolve()
        discovered_npm = shutil.which("npm")
        local_npm = node.parent / "npm"
        npm_path = local_npm if local_npm.is_file() else Path(discovered_npm).resolve() if discovered_npm else local_npm
        candidates.append((node.parent, node, str(npm_path)))
    nvm = Path(os.environ.get("NVM_DIR", str(Path.home() / ".nvm"))) / "versions" / "node"
    if nvm.is_dir():
        for install in sorted(nvm.iterdir(), reverse=True):
            if install.is_dir():
                candidates.append((install / "bin", install / "bin" / "node", str(install / "bin" / "npm")))
    for directory, node, npm_cmd in candidates:
        try:
            version = subprocess.run([str(node), "--version"], capture_output=True, text=True, timeout=3, check=True).stdout.strip().removeprefix("v")
            if version.split(".")[:len(pin.split("."))] != pin.split("."):
                continue
            npm = None
            if npm_pin:
                if not npm_cmd:
                    continue
                child_path = str(directory) + os.pathsep + os.environ.get("PATH", "")
                env = dict(os.environ, PATH=child_path)
                npm = subprocess.run([npm_cmd, "--version"], env=env, capture_output=True, text=True, timeout=5, check=True).stdout.strip()
                if npm != npm_pin:
                    continue
            return directory, version, npm, node, npm_cmd
        except (OSError, subprocess.SubprocessError):
            continue
    raise ValueError(f"no available Node {pin}" + (f" with npm {npm_pin}" if npm_pin else "") + "; install it separately or put a compatible installation on PATH")


def usage():
    print(bp_views.help_text(), file=sys.stderr)


def _status_server_valid(root):
    if not root.is_dir():
        return False
    state, origin = probe(root, "git", "--no-optional-locks", "remote", "get-url", "origin")
    return state == "ok" and is_expected_origin(origin, "FrankPizz10/beer-passport-server")


def _status_report(roots):
    """Collect local evidence without acquiring, releasing or repairing resources."""
    checkout = startup.inspect("hub", roots["hub"], True, None)
    leases = []
    for component in ("shared", "auth", "mobile", "admin", "franksim"):
        lease = _read_lease(component)
        state = "unknown" if lease and lease.get("_invalid") else "recorded" if lease and lease.get("created") else "unowned"
        leases.append(dict(component=component, state=state, live_verification="not checked"))
    devices = _paired_ios_status()
    if checkout.get("checkout") != "ok" or not _status_server_valid(roots["server"]):
        return dict(schema_version=1, checkout=checkout, leases=leases, devices=devices,
                    readiness=dict(shared="unknown", backend_revision="unknown", auth="unknown",
                                   riley="unknown", remote="unchecked", launch="not verified"),
                    next_action="Inspect the hub and server checkout identities before checking services.")
    runtime = _shared_runtime(roots["server"])
    snapshots = [_compose_snapshot(roots["server"], runtime["compose"], project,
                 allow_legacy_postgres=True, postgres_port=runtime["postgres_port"],
                 api_port=runtime["api_port"]) for project in
                 (runtime["project"], f"beerpassport-frank-{os.getuid()}")]
    healthy = any(_compose_healthy(s) for s in snapshots)
    unknown = any(s is None for s in snapshots)
    peer = None
    try:
        peer = _peer_shared_snapshot(roots["server"])
    except ValueError:
        unknown = True
    local = _read_lease("shared")
    owned = False
    revision_stale = False
    revision_matches = False
    if local and not local.get("_invalid"):
        saved = local.get("identity") or {}
        saved = saved if isinstance(saved, dict) else {}
        current = _identity(roots["server"], "shared", "normal") or {}
        revision_stale = bool(saved.get("revision") and current.get("revision")
                              and saved["revision"] != current["revision"])
        revision_matches = bool(saved.get("revision") and saved.get("revision") == current.get("revision"))
        owned = (bool(local.get("created")) and bool(current) and local.get("state") not in ("stopping", "stopped")
                 and all(saved.get(k) == current.get(k) for k in ("root", "revision", "device", "inode"))
                 and _compose_healthy(_owned_compose_snapshot(roots["server"], saved)))
    if peer:
        recorded = peer[0]["identity"].get("revision")
        current = (_identity(roots["server"], "shared", "normal") or {}).get("revision")
        revision_stale = bool(recorded and current and recorded != current)
        revision_matches = bool(recorded and recorded == current)
    auth = auth_ready()
    fixture = bool(auth and healthy and franksim.account_ready(sys.modules[__name__], roots))
    stack = ("borrowed" if peer else "verified owned containers" if owned else
             "verified containers, ownership unknown" if healthy else "unknown" if unknown else "not running")
    uncertain = any(d.get("state") in ("unknown", "stale") for d in devices)
    frank = any(d.get("owner") == "frank" for d in devices)
    if uncertain or frank:
        action = "Inspect ./bp franksim status and the owning worktree before changing sessions."
    elif revision_stale:
        action = "Ask the shared stack owner to inspect the changed backend checkout before launch."
    elif unknown or not (owned or peer):
        action = "Check Docker and shared ownership with ./bp services; preserve unverified resources."
    elif not auth or not fixture:
        action = "Inspect Auth Emulator and the local Riley fixture before launching."
    else:
        action = "Try ./bp franksim. Release, device and sign-in checks still run at launch."
    return dict(schema_version=1, checkout=checkout, leases=leases, devices=devices,
                readiness=dict(shared=stack, backend_revision=("stale" if revision_stale else "matches recorded checkout" if revision_matches else "unknown"),
                               auth="verified" if auth else "unknown",
                               riley="verified" if fixture else "unknown",
                               remote="unchecked", launch="not verified"), next_action=action)


def _human_status(report):
    checkout = report["checkout"]
    branch = checkout.get("branch", "unknown")
    head = checkout.get("head", "unknown")[:8]
    dirty = "changed" if checkout.get("dirty") else "clean" if "dirty" in checkout else "unknown"
    lines = ["BeerPassport workspace", f"  Hub: {branch} · {head} · {dirty}",
             f"  Checkout: {checkout['checkout']} · remote and PRs unchecked", "Hub ownership records"]
    for lease in report["leases"]:
        lines.append(f"  {lease['component']}: {lease['state']}" +
                     (" (live ownership unchecked)" if lease["state"] == "recorded" else ""))
    for device in report["devices"]:
        lines.append(f"  iOS {device.get('owner', 'unknown')}: {device.get('state', 'unknown')}"
                     + (f" · {device['device']}" if device.get("device") else ""))
    ready = report["readiness"]
    lines += ["Local readiness", f"  Shared stack: {ready['shared']}",
              f"  Backend revision: {ready['backend_revision']}",
              f"  Auth configuration: {ready['auth']}", f"  Riley fixture: {ready['riley']}",
              "  Full launch readiness: unknown", "Next: " + report["next_action"]]
    return "\n".join(lines)


def main(argv=None):
    global GIT_DIR, RUNS, LOCKS, SELECTED_HUB
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] != "--owner-hub":
        return _main(args)
    if len(args) < 3:
        print("Usage: ./bp --owner-hub <checkout> <inspection or guarded recovery command>", file=sys.stderr)
        return 2
    hub = Path(args[1]).expanduser().resolve()
    command = args[2:]
    allowed = (command in (["status"], ["status", "--human"], ["status", "--json"], ["status", "--jsonl"], ["status", "--owners"],
                           ["fix"], ["fix", "--json"], ["fix", "reset", "--plan"], ["fix", "reset", "--plan", "--json"],
                           ["franksim", "stop"], ["franksim", "status"], ["franksim", "status", "--json"])
               or (len(command) == 3 and command[:2] == ["down", "--owned"] and
                   command[2] in ("shared", "auth", "mobile", "admin"))
               or (len(command) == 4 and command[:2] == ["fix", "inspect"] and command[3] == "--json"
                   and command[2] in bp_fix.COMPONENTS)
               or (len(command) in (3, 4) and command[:2] == ["down", "--force"] and command[2] == "shared")
               or (len(command) >= 3 and command[0] == "fix" and
                   ((command[1] == "inspect" and len(command) == 3) or
                    (command[1] in ("repair", "archive") and len(command) in (4, 5)
                     and (command[2] != "auth" or command[1] != "repair" or command[3] == "--plan")))))
    if not allowed:
        print("bp: owner selection supports inspection and guarded recovery only", file=sys.stderr)
        return 2
    try:
        matches = [directory for directory, checkout in bp_dashboard._hub_dirs(sys.modules[__name__])
                   if checkout.resolve() == hub]
        if len(matches) != 1 or not (hub / ".git").exists() or validate_repo({"hub": hub}, "hub"):
            raise ValueError("Owning hub is absent or does not belong to this repository")
        directory = matches[0]
        gitfile = hub / ".git"
        actual = ((hub / gitfile.read_text().strip().removeprefix("gitdir: ")).resolve()
                  if gitfile.is_file() else gitfile.resolve())
        if actual != directory.resolve():
            raise ValueError("Owning hub metadata does not match its checkout")
    except (OSError, ValueError) as error:
        print("bp: " + str(error), file=sys.stderr)
        return 3
    previous = GIT_DIR, RUNS, LOCKS, SELECTED_HUB
    try:
        GIT_DIR, RUNS, LOCKS, SELECTED_HUB = directory, directory / "bp-runs", directory / "bp-locks", hub
        return _main(command)
    finally:
        GIT_DIR, RUNS, LOCKS, SELECTED_HUB = previous


SELECTED_HUB = None


def _main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    roots = roots_from_env()
    if SELECTED_HUB is not None:
        roots["hub"] = SELECTED_HUB
    if args and args[0] == "worktree":
        repos = {name: (roots[name], "https://github.com/FrankPizz10/" + PROJECTS[name][1] + ".git")
                 for name in roots}
        return agent_worktrees.main(args[1:], repos, WORKSPACE)
    def show_help(command=None):
        color = bp_presentation.color_enabled()
        print(bp_views.color_help(bp_views.help_text(command), color))
    if args in (["--help"], ["-h"], ["help"]):
        show_help()
        return 0
    if len(args) == 2 and args[0] == "help" and args[1] in bp_views.HELP:
        show_help(args[1])
        return 0
    if (len(args) >= 2 and args[0] in bp_views.HELP and args[-1] in ("--help", "-h")
            and (args[0] != "exec" or len(args) == 2)):
        show_help(args[0])
        return 0
    if args == ["guide"]:
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            print("bp: guide requires a terminal; use ./bp --help", file=sys.stderr)
            return 2
        return bp_views.guide(sys.stdin, sys.stdout)
    if args and args[0] == "fix":
        return bp_fix.main(sys.modules[__name__], roots, args[1:])
    if args[:2] == ["down", "--force"]:
        if len(args) < 3 or args[2] != "shared":
            print("bp: force shutdown supports only shared", file=sys.stderr)
            return 2
        return bp_force.main(sys.modules[__name__], roots, args[3:])
    if args in (["launch", "status"], ["launch", "status", "--json"]):
        result = validate_repo(roots, "hub")
        if result:
            return result
        try:
            report = bp_views.launch_progress(roots["hub"])
        except (OSError, ValueError) as error:
            print(f"bp: launch status: {error}", file=sys.stderr)
            return 2
        print(json.dumps(report) if "--json" in args else bp_views.launch_text(report))
        return 0
    if args == ["status", "--json"]:
        report = _status_report(roots)
        print(json.dumps(report))
        return 0 if report["checkout"]["checkout"] == "ok" else 2
    if args in (["status"], ["status", "--human"], ["status", "--branches"], ["status", "--owners"]):
        report = bp_dashboard.collect(sys.modules[__name__], roots)
        section = args[1][2:] if len(args) == 2 and args[1] in ("--branches", "--owners") else None
        color = bp_presentation.color_enabled()
        print(bp_dashboard.render(report, color, section))
        hub = next(b for b in report["branches"] if b["name"] == "hub")
        return 0 if hub["checkout"] == "ok" else 2
    if args in (["franksim", "status"], ["franksim", "status", "--json"], ["franksim", "status", "--human"]):
        lease = _read_lease("franksim")
        devices = [row for row in _paired_ios_status()
                   if row.get("owner") == "frank" or row.get("state") == "unknown"]
        if "--json" in args:
            public_lease = {k: v for k, v in (lease or {}).items()
                            if k in ("state", "run_id", "identity", "_invalid")}
            print(json.dumps(dict(schema_version=1, lease=public_lease, devices=devices,
                                  session_health="unknown")))
        else:
            report = bp_dashboard.collect(sys.modules[__name__], roots)
            color = bp_presentation.color_enabled()
            print(bp_dashboard.frank_render(report, color))
        return 0
    if args == ["franksim", "status", "--jsonl"]:
        return franksim.main(sys.modules[__name__], ["status"], roots)
    if args and args[0] == "franksim":
        try:
            return franksim.main(sys.modules[__name__], args[1:], roots)
        except (ValueError, OSError, subprocess.SubprocessError, RuntimeError) as error:
            print(f"bp: franksim: {error}", file=sys.stderr)
            return 3
    if len(args) >= 2 and args[0] in ("runtime", "exec") and args[1] in ("mobile", "server", "admin"):
        if (args[0] == "runtime" and not (len(args) == 2 or args[2:] == ["--json"])) or (args[0] == "exec" and (len(args) < 4 or args[2] != "--")):
            usage()
            return 2
        repo = args[1]
        result = validate_repo(roots, repo)
        if result:
            return result
        try:
            directory, version, npm, node, npm_cmd = runtime_bin(roots[repo])
        except (ValueError, OSError, json.JSONDecodeError) as error:
            print(f"bp: {repo} runtime: {error}", file=sys.stderr)
            return 2
        if args[0] == "runtime":
            report = {"repository": repo, "node": version, "npm": npm, "bin": str(directory)}
            print(json.dumps(report) if "--json" in args else
                  f"{repo}: Node {version} · npm {npm or 'unknown'}\n  {directory}")
            return 0
        env = dict(os.environ, PATH=str(directory) + os.pathsep + os.environ.get("PATH", ""))
        # Pin command lookup for bare node/npm invocations as well as child shims.
        if node:
            env["PATH"] = str(Path(node).parent) + os.pathsep + env["PATH"]
        try:
            return subprocess.run(args[3:], cwd=roots[repo], env=env, check=False).returncode
        except FileNotFoundError:
            print(f"bp: required command unavailable: {args[3]}", file=sys.stderr)
            return 127
        except OSError as error:
            print(f"bp: cannot run {args[3]}: {error}", file=sys.stderr)
            return 126
    if args == ["status", "--jsonl"]:
        result = run_repo(roots, "hub", [sys.executable, str(HUB / "scripts/startup.py"), "hub", "--root", str(roots["hub"]), "--local"])
        for component in ("shared", "auth", "mobile", "admin", "franksim"):
            lease = _read_lease(component)
            ownership = "unknown" if lease and lease.get("_invalid") else "recorded" if lease and lease.get("created") else "unowned"
            report = {"component": component, "ownership": ownership,
                      "run_id": lease.get("run_id") if lease else None,
                      "scope": "this hub worktree", "live_verification": "not checked"}
            if component == "mobile" and lease and not lease.get("_invalid"):
                identity = lease.get("identity", {})
                report["session"] = {key: identity.get(key) for key in (
                    "root", "revision", "mode", "account", "simulator_owner",
                    "simulator_udid", "simulator_name", "metro_port")}
            print(json.dumps(report))
        for device in _paired_ios_status():
            print(json.dumps(device))
        sys.stdout.flush()
        _status_explanation(roots)
        return result
    if args in (["doctor"], ["doctor", "--json"]):
        status = 0
        for repo in ("hub", "mobile", "server", "admin"):
            if "--json" in args:
                code = run_repo(roots, repo, [sys.executable, str(HUB / "scripts/startup.py"), repo,
                                              "--root", str(roots[repo]), "--local"])
            else:
                report = startup.inspect(repo, roots[repo], True, None)
                bp_presentation.print_report(bp_presentation.doctor_text(report))
                code = 0 if report["checkout"] == "ok" else 2
            if code and not status:
                status = code
        return status
    if args in (["services"], ["services", "--json"], ["services", "--jsonl"]):
        checks = {"shared-postgres": _port_state(54329), "auth-emulator": _port_state(9099),
                  "api": _port_state(3000), "admin-web": _port_state(3001)}
        if "--json" in args:
            print(json.dumps(dict(schema_version=1, checks=[dict(check=n, result=s, bounded=True)
                                                          for n, s in checks.items()])))
            return 0
        for name, state in checks.items():
            if "--jsonl" in args:
                print(json.dumps({"check": name, "result": state, "bounded": True}))
            else:
                print(f"{name}: port {state} (listener check only)")
        return 0
    if args in (["doctor", "mobile"], ["doctor", "mobile", "--json"]):
        command = ["npm", "run", "--silent", "ios:doctor", "--", "--json"]
        if "--json" in args:
            return run_repo(roots, "mobile", command)
        result = validate_repo(roots, "mobile")
        if result:
            return result
        try:
            child = subprocess.run(command, cwd=roots["mobile"], stdout=subprocess.PIPE, text=True, check=False)
            report = json.loads(child.stdout)
            bp_presentation.print_report(bp_presentation.doctor_text(report))
            return child.returncode
        except (OSError, ValueError) as error:
            print(f"bp: mobile doctor report unavailable: {error}", file=sys.stderr)
            return 2
    if len(args) in (2, 3) and args[0] == "up" and args[1] in ("shared", "mobile", "admin", "auth"):
        if len(args) == 3 and not (args[1] == "mobile" and args[2] == "--synthetic-auth"):
            usage()
            return 2
        mode = "synthetic" if len(args) == 3 else "normal"
        return _service_up(args[1], roots, mode)
    if args[:2] == ["down", "--owned"]:
        selected = args[2] if len(args) == 3 else "all" if len(args) == 2 else None
        if selected not in ("shared", "mobile", "admin", "auth", "all"):
            usage()
            return 2
        components = ("admin", "mobile", "auth", "shared") if selected == "all" else (selected,)
        for component in components:
            code = _service_down_owned(component, roots)
            if code:
                return code
        return 0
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
