"""Opt-in Docker integration coverage for bp's real shared-service lifecycle.

Run with BP_RUN_DOCKER_INTEGRATION=1. This harness creates a temporary Git
checkout, Compose project, ports, volume and bp lease/lock directories.
"""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
import uuid
from unittest.mock import patch

import bp_cli


ENABLED = os.environ.get("BP_RUN_DOCKER_INTEGRATION") == "1"


def _run(command, *, cwd=None, check=True, timeout=45):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                            timeout=timeout, check=False)
    if check and result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}): {command[0]} {command[1] if len(command) > 1 else ''}")
    return result


def _free_port():
    sock = socket.socket()
    try:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]
    finally:
        sock.close()


@unittest.skipUnless(ENABLED, "set BP_RUN_DOCKER_INTEGRATION=1 to run isolated Docker lifecycle tests")
class SharedLifecycleIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="bp-shared-it-")
        cls.base = Path(cls.temp.name)
        cls.root = cls.base / "server-fixture"
        cls.root.mkdir()
        cls.project = "bp-it-" + uuid.uuid4().hex[:12]
        cls.foreign_project = cls.project + "-foreign"
        cls.pg_port, cls.api_port = _free_port(), _free_port()
        while cls.pg_port == cls.api_port:
            cls.api_port = _free_port()
        cls.projects = {cls.project, cls.foreign_project}
        cls.volume_names = {f"{name}_beerpassport-postgres-data" for name in cls.projects}
        cls.compose = cls.root / "docker-compose.local.yml"
        cls.compose.write_text(f'''services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_HOST_AUTH_METHOD: trust
    ports:
      - "127.0.0.1:${{BP_IT_PG_PORT}}:5432"
    volumes:
      - beerpassport-postgres-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 1s
      timeout: 2s
      retries: 30
  api:
    image: nginx:alpine
    command: ["nginx", "-g", "daemon off;"]
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
    ports:
      - "127.0.0.1:${{BP_IT_API_PORT}}:3000"
volumes:
  beerpassport-postgres-data: {{}}
''')
        (cls.root / "nginx.conf").write_text("server { listen 3000; location / { return 200 'bp-it'; } }\n")
        _run(["git", "init", "-q"], cwd=cls.root)
        _run(["git", "remote", "add", "origin",
              "git@github.com:FrankPizz10/beer-passport-server.git"], cwd=cls.root)
        _run(["git", "add", "docker-compose.local.yml", "nginx.conf"], cwd=cls.root)
        _run(["git", "-c", "user.name=bp integration", "-c", "user.email=bp-integration@example.invalid",
              "commit", "-qm", "isolated lifecycle fixture"], cwd=cls.root)
        _run(["docker", "info"], check=True)
        cls.original_env = {key: os.environ.get(key) for key in ("BP_IT_PG_PORT", "BP_IT_API_PORT")}
        os.environ["BP_IT_PG_PORT"] = str(cls.pg_port)
        os.environ["BP_IT_API_PORT"] = str(cls.api_port)
        cls.roots = {name: cls.root for name in bp_cli.DEFAULTS}
        cls.roots["hub"] = bp_cli.HUB
        cls.ownership = cls.base / "ownership"
        cls.runs = cls.ownership / "runs"
        cls.locks = cls.ownership / "locks"
        cls.runs.mkdir(parents=True)
        cls.locks.mkdir(parents=True)
        cls.runtime = {"compose": cls.compose, "project": cls.project,
                       "postgres_port": cls.pg_port, "api_port": cls.api_port}
        cls.created_projects = set()
        cls._assert_isolated(cls.project)
        cls._assert_isolated(cls.foreign_project)

    @classmethod
    def tearDownClass(cls):
        try:
            cls._cleanup_test_resources()
        finally:
            if hasattr(cls, "original_env"):
                for key, value in cls.original_env.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
            if hasattr(cls, "temp"):
                cls.temp.cleanup()

    @classmethod
    def _compose(cls, project, *args, check=True):
        return _run(["docker", "compose", "-p", project, "-f", str(cls.compose), *args],
                    cwd=cls.root, check=check)

    @classmethod
    def _compose_ids(cls, project):
        result = cls._compose(project, "ps", "--all", "--format", "json")
        output = result.stdout.strip()
        if not output:
            return []
        try:
            rows = json.loads(output)
            if isinstance(rows, dict):
                rows = [rows]
        except ValueError:
            rows = [json.loads(line) for line in output.splitlines() if line.strip()]
        ids = [row.get("ID") or row.get("Id") for row in rows]
        full_ids = [_run(["docker", "inspect", "--format", "{{.Id}}", cid]).stdout.strip()
                    for cid in ids]
        return sorted(full_ids)

    @classmethod
    def _project_container_ids(cls, project):
        result = _run(["docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"])
        return sorted(line for line in result.stdout.splitlines() if line)

    @classmethod
    def _project_network_ids(cls, project):
        result = _run(["docker", "network", "ls", "-q", "--filter", f"label=com.docker.compose.project={project}"])
        return sorted(line for line in result.stdout.splitlines() if line)

    @classmethod
    def _remove_project_networks(cls, project):
        for network_id in cls._project_network_ids(project):
            label = _run(["docker", "network", "inspect", "--format",
                          '{{index .Labels "com.docker.compose.project"}}', network_id], check=False)
            if label.returncode == 0 and label.stdout.strip() == project:
                _run(["docker", "network", "rm", network_id], check=False)

    @classmethod
    def _assert_isolated(cls, project):
        if cls._project_container_ids(project):
            raise AssertionError(f"test Compose project already has containers: {project}")
        if cls._project_network_ids(project):
            raise AssertionError(f"test Compose project already has networks: {project}")
        volume = f"{project}_beerpassport-postgres-data"
        result = _run(["docker", "volume", "inspect", volume], check=False)
        if result.returncode == 0:
            raise AssertionError(f"test volume already exists: {volume}")
        if project == cls.project:
            for port in (cls.pg_port, cls.api_port):
                if bp_cli._port_state(port) != "free":
                    raise AssertionError(f"isolated test port is already occupied: {port}")

    @classmethod
    def _verify_project_ids(cls, project, ids):
        for cid in ids:
            result = _run(["docker", "inspect", "--format",
                           '{{index .Config.Labels "com.docker.compose.project"}}|{{index .Config.Labels "com.docker.compose.project.working_dir"}}',
                           cid])
            if result.stdout.strip() != f"{project}|{cls.root}":
                raise AssertionError("test container ownership labels do not match the isolated fixture")

    @classmethod
    def _cleanup_test_resources(cls):
        if not shutil.which("docker"):
            return
        for project in sorted(getattr(cls, "created_projects", set())):
            for cid in cls._project_container_ids(project):
                if not cid:
                    continue
                result = _run(["docker", "inspect", "--format",
                               '{{index .Config.Labels "com.docker.compose.project"}}|{{index .Config.Labels "com.docker.compose.project.working_dir"}}',
                               cid], check=False)
                if result.returncode or result.stdout.strip() != f"{project}|{cls.root}":
                    continue
                _run(["docker", "stop", cid], check=False)
                _run(["docker", "rm", cid], check=False)
            volume = f"{project}_beerpassport-postgres-data"
            inspected = _run(["docker", "volume", "inspect", "--format",
                              '{{index .Labels "com.docker.compose.project"}}', volume], check=False)
            if inspected.returncode == 0 and inspected.stdout.strip() == project:
                _run(["docker", "volume", "rm", volume], check=False)
            cls._remove_project_networks(project)

    def _bp(self, operation, *, runtime=None):
        settings = self.runtime if runtime is None else runtime
        with patch.object(bp_cli, "RUNS", self.runs), patch.object(bp_cli, "LOCKS", self.locks), \
                patch.object(bp_cli, "IOS_OWNERS", self.ownership / "ios-owners"), \
                patch.object(bp_cli, "COMMON_GIT_DIR", self.ownership / "git-common"), \
                patch.object(bp_cli.bp_provenance, "build_environment", return_value=dict(os.environ)), \
                patch.object(bp_cli, "_shared_runtime", return_value=settings):
            if operation == "up":
                return bp_cli._service_up("shared", self.roots)
            return bp_cli._service_down_owned("shared", self.roots)

    def test_actual_shared_lifecycle_is_isolated_and_safe(self):
        started = time.monotonic()
        # The foreign project is deliberately bound to the isolated test ports.
        self._assert_isolated(self.foreign_project)
        self.created_projects.add(self.foreign_project)
        self._compose(self.foreign_project, "up", "-d", "postgres", "api")
        foreign_ids = self._compose_ids(self.foreign_project)
        self._verify_project_ids(self.foreign_project, foreign_ids)
        self.assertTrue(bp_cli._wait_compose_ready(self.root, self.compose, self.foreign_project,
                                                   postgres_port=self.pg_port, api_port=self.api_port))
        self.assertEqual(self._bp("up"), 3, "foreign port occupiers must block startup")
        self.assertEqual(self._bp("down"), 0, "without an ownership lease, shutdown is a no-op")
        self.assertEqual(self._compose_ids(self.foreign_project), foreign_ids)
        self._cleanup_one_project(self.foreign_project)
        self.assertEqual(self._compose_ids(self.foreign_project), [])

        # Start the expected project outside bp: it must be borrowed, never leased/stopped.
        self._assert_isolated(self.project)
        self.created_projects.add(self.project)
        self._compose(self.project, "up", "-d", "postgres", "api")
        borrowed_ids = self._compose_ids(self.project)
        self._verify_project_ids(self.project, borrowed_ids)
        self.assertTrue(bp_cli._wait_compose_ready(self.root, self.compose, self.project,
                                                   postgres_port=self.pg_port, api_port=self.api_port))
        with patch.object(bp_cli, "execute") as execute:
            self.assertEqual(self._bp("up"), 0)
            execute.assert_not_called()
        self.assertFalse((self.runs / "shared.json").exists())
        self.assertEqual(self._bp("down"), 0)
        self.assertEqual(self._compose_ids(self.project), borrowed_ids)
        self._cleanup_one_project(self.project)
        self.assertEqual(self._compose_ids(self.project), [])
        self.runs.mkdir(exist_ok=True)

        # Create stopped owned containers to exercise the actual inspection failure guard.
        self._assert_isolated(self.project)
        self.created_projects.add(self.project)
        self._compose(self.project, "create", "postgres", "api")
        actual_run = bp_cli.subprocess.run

        def fail_inspect(command, *args, **kwargs):
            if command and command[:2] == ["docker", "inspect"]:
                return subprocess.CompletedProcess(command, 1, "", "inspection unavailable")
            return actual_run(command, *args, **kwargs)

        with patch.object(bp_cli, "RUNS", self.runs), patch.object(bp_cli, "LOCKS", self.locks), \
                patch.object(bp_cli, "COMMON_GIT_DIR", self.ownership / "git-common"), \
                patch.object(bp_cli, "_shared_runtime", return_value=self.runtime), \
                patch.object(bp_cli.subprocess, "run", side_effect=fail_inspect), \
                patch.object(bp_cli, "execute") as execute:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 3)
            execute.assert_not_called()
            self.assertFalse((self.runs / "shared.json").exists())
        self._cleanup_one_project(self.project)
        self.assertEqual(self._compose_ids(self.project), [])
        self.runs.mkdir(exist_ok=True)

        # Actual bp cold, warm, shutdown, restart and repeated shutdown.
        self._assert_isolated(self.project)
        self.created_projects.add(self.project)
        self.assertEqual(self._bp("up"), 0)
        self.created_projects.add(self.project)
        lease = json.loads((self.runs / "shared.json").read_text())
        original_ids = sorted(lease["identity"]["containers"])
        self.assertTrue(lease["created"])
        self._verify_project_ids(self.project, original_ids)
        # A second hub worktree borrows only the exact recorded healthy stack.
        common = self.ownership / "git-common"
        peer_runs = common / "worktrees" / "owner" / "bp-runs"
        peer_runs.mkdir(parents=True)
        (peer_runs / "shared.json").write_text(json.dumps(lease))
        borrower_runs = self.ownership / "borrower-runs"
        borrower_locks = self.ownership / "borrower-locks"
        with patch.object(bp_cli, "COMMON_GIT_DIR", common), \
                patch.object(bp_cli, "GIT_DIR", common / "worktrees" / "borrower"), \
                patch.object(bp_cli, "RUNS", borrower_runs), \
                patch.object(bp_cli, "LOCKS", borrower_locks), \
                patch.object(bp_cli, "_shared_runtime", return_value=self.runtime), \
                patch.object(bp_cli, "execute") as execute:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_not_called()
            self.assertFalse((borrower_runs / "shared.json").exists())
        self.assertEqual(sorted(self._compose_ids(self.project)), original_ids)
        # A paired simulator lease in the isolated guard prevents shutdown.
        isolated_owners = self.ownership / "guard-test"
        isolated_owners.mkdir(mode=0o700)
        (isolated_owners / "device").mkdir(mode=0o700)
        (isolated_owners / "device" / "owner.json").write_text('{"owner":"codex"}')
        with patch.object(bp_cli, "RUNS", self.runs), patch.object(bp_cli, "LOCKS", self.locks), \
                patch.object(bp_cli, "IOS_OWNERS", isolated_owners), \
                patch.object(bp_cli, "_shared_runtime", return_value=self.runtime):
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
        self.assertEqual(sorted(self._compose_ids(self.project)), original_ids)
        self.assertTrue(all(row["running"] for row in _snapshot_rows(self.project)))
        with patch.object(bp_cli, "execute") as execute:
            self.assertEqual(self._bp("up"), 0)
            execute.assert_not_called()
        self.assertEqual(sorted(json.loads((self.runs / "shared.json").read_text())["identity"]["containers"]), original_ids)
        postgres_id = next(row["id"] for row in _snapshot_rows(self.project) if row["service"] == "postgres")
        marker = "bp_it_" + uuid.uuid4().hex
        _run(["docker", "exec", postgres_id, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "postgres",
              "-c", "CREATE TABLE bp_harness_probe (key text primary key, payload text);"])
        _run(["docker", "exec", postgres_id, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "postgres",
              "-c", f"INSERT INTO bp_harness_probe VALUES ('{marker}', 'persistent');"])
        self.assertEqual(self._bp("down"), 0)
        self.assertEqual(sorted(self._compose_ids(self.project)), original_ids)
        stopped = _snapshot_rows(self.project)
        self.assertTrue(stopped and all(not row["running"] for row in stopped))
        self.assertEqual(json.loads((self.runs / "shared.json").read_text())["state"], "stopped")
        self.assertEqual(self._bp("up"), 0)
        restarted_ids = sorted(json.loads((self.runs / "shared.json").read_text())["identity"]["containers"])
        self.assertEqual(restarted_ids, original_ids)
        postgres_id = next(row["id"] for row in _snapshot_rows(self.project) if row["service"] == "postgres")
        result = _run(["docker", "exec", postgres_id, "psql", "-At", "-U", "postgres", "-d", "postgres",
                       "-c", f"SELECT payload FROM bp_harness_probe WHERE key='{marker}';"])
        self.assertEqual(result.stdout.strip(), "persistent")
        # Simulate an interrupted restart after PostgreSQL came up. Only the
        # fixture's exact API container may be started on retry.
        import bp_shared_restart as restart
        import bp_dashboard
        from contextlib import nullcontext
        api_id = next(row["id"] for row in _snapshot_rows(self.project) if row["service"] == "api")
        _run(["docker", "stop", api_id])
        current_lease = json.loads((self.runs / "shared.json").read_text())
        with patch.object(bp_cli, "RUNS", self.runs), patch.object(bp_cli, "LOCKS", self.locks), \
                patch.object(bp_cli, "IOS_OWNERS", self.ownership / "restart-owners"), \
                patch.object(bp_cli, "_shared_runtime", return_value=self.runtime), \
                patch.object(bp_dashboard, "collect", return_value={"leases": [
                    dict(component="shared", record=current_lease, hub=str(self.root))]}), \
                patch.object(restart, "owner_context", return_value=nullcontext()), \
                patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True):
            proposal = restart.plan(bp_cli, self.roots)
            with patch("builtins.input", return_value="RESTART " + proposal["id"]):
                self.assertEqual(restart.apply(bp_cli, self.roots, proposal["id"]), 0)
            with self.assertRaisesRegex(ValueError, "running"):
                restart.plan(bp_cli, self.roots)
        self.assertEqual(sorted(self._compose_ids(self.project)), original_ids)
        result = _run(["docker", "exec", postgres_id, "psql", "-At", "-U", "postgres", "-d", "postgres",
                       "-c", f"SELECT payload FROM bp_harness_probe WHERE key='{marker}';"])
        self.assertEqual(result.stdout.strip(), "persistent")
        self.assertEqual(self._bp("down"), 0)
        self.assertEqual(self._bp("down"), 0)
        print(f"isolated bp shared integration duration: {time.monotonic() - started:.2f}s")

    @classmethod
    def _cleanup_one_project(cls, project):
        for cid in cls._project_container_ids(project):
            result = _run(["docker", "inspect", "--format",
                           '{{index .Config.Labels "com.docker.compose.project"}}|{{index .Config.Labels "com.docker.compose.project.working_dir"}}',
                           cid], check=False)
            if result.returncode == 0 and result.stdout.strip() == f"{project}|{cls.root}":
                _run(["docker", "stop", cid], check=False)
                _run(["docker", "rm", cid], check=False)
        volume = f"{project}_beerpassport-postgres-data"
        inspected = _run(["docker", "volume", "inspect", "--format",
                          '{{index .Labels "com.docker.compose.project"}}', volume], check=False)
        if inspected.returncode == 0 and inspected.stdout.strip() == project:
            _run(["docker", "volume", "rm", volume], check=False)
        cls._remove_project_networks(project)


def _snapshot_rows(project):
    rows = []
    for cid in SharedLifecycleIntegration._compose_ids(project):
        result = _run(["docker", "inspect", "--format",
                       '{{.Id}}|{{.State.Running}}|{{index .Config.Labels "com.docker.compose.service"}}', cid])
        full_id, running, service = result.stdout.strip().split("|", 2)
        rows.append({"id": full_id, "running": running == "true", "service": service})
    return rows


if __name__ == "__main__":
    unittest.main()
