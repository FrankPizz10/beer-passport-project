"""Regression coverage for guarded legacy recovery and guided launch."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import bp_archive as archive
import bp_cli as bp
import bp_fix as fix
import bp_resources as resources
import bp_force as force
import bp_shared_inspect as shared_inspect


class GuidedRecoveryTests(unittest.TestCase):
    def test_guided_reset_archives_before_replanning_shared_restart(self):
        from types import SimpleNamespace
        lease = dict(component="franksim", hub="/fixture", verified=False)
        reports = iter([dict(leases=[lease]), dict(leases=[])])
        dashboard = SimpleNamespace(collect=lambda *a: next(reports))
        auth = SimpleNamespace(evidence=lambda *a: dict(borrowers=[]))
        actions = [dict(kind="archive_record"), dict(kind="restart_shared", plan_id="restart")]
        calls = []
        def fake_module(name):
            if name == "bp_presentation":
                return SimpleNamespace(print_report=lambda *a: None)
            if name == "bp_archive":
                return SimpleNamespace(apply=lambda *a: calls.append("archive"))
            if name == "bp_shared_restart":
                def restart(*a):
                    calls.append("restart")
                    raise ValueError("fixture complete")
                return SimpleNamespace(apply=restart)
            raise AssertionError(name)
        with patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
             patch.object(fix, "enrich_shared"), patch.object(fix, "owner_context", return_value=contextlib.nullcontext()), \
             patch.object(fix, "archive_preview", return_value=(dict(id="archive"), None)), \
             patch.object(fix, "reset_contract", return_value=dict(actions=actions, status="blocked", blockers=[], next_command=None)), \
             patch.object(fix, "module", side_effect=fake_module):
            with self.assertRaisesRegex(ValueError, "fixture complete"):
                fix.execute_reset(None, {}, dashboard, auth)
        self.assertEqual(calls, ["archive", "restart"])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="bp-guided-test-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / "mobile"
        self.root.mkdir()
        def git(*args):
            return subprocess.run(["git", *args], cwd=self.root, capture_output=True,
                                  text=True, check=True).stdout.strip()
        git("init", "-b", "main")
        git("remote", "add", "origin", "https://github.com/FrankPizz10/beer-passport.git")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--allow-empty", "-m", "initial")
        self.revision = git("rev-parse", "HEAD")
        (self.root / "package.json").write_text("{}")
        (self.root / "firebase.json").write_text('{"emulators":{"auth":{"port":9099}}}')
        self.identity = dict(root=str(self.root), revision=self.revision, mode="test",
                             device=self.root.stat().st_dev, inode=self.root.stat().st_ino,
                             metro_port="8081", simulator_udid="device")
        self.record = self.base / "franksim.json"
        self.record.write_text(json.dumps(dict(identity=self.identity, created=True, run_id="run",
                                                manager_pid=12345, socket=str(self.base / "missing"))))
        self.roots = dict(mobile=self.root)

    def test_remount_requires_registered_git_history_and_same_inode(self):
        current = dict(self.identity, device=self.identity["device"] + 1)
        self.assertTrue(resources.checkout_continuity(self.root, self.root, self.identity, current))
        self.assertFalse(resources.checkout_continuity(self.root, self.root, dict(self.identity, inode=0), current))
        self.assertFalse(resources.checkout_continuity(self.root, self.root, dict(self.identity, revision="0"*40), current))
        other = self.base / "other"
        other.mkdir()
        self.assertFalse(resources.checkout_continuity(self.root, other, self.identity, current))

    def test_legacy_archive_checks_target_device_and_does_not_touch_resources(self):
        current = dict(self.identity, device=self.identity["device"] + 1)
        with patch.object(bp, "_lease_path", return_value=self.record), \
             patch.object(bp, "frank_checkout", return_value=self.root), \
             patch.object(bp, "_identity", return_value=current), \
             patch.object(resources, "device_shutdown", return_value=True) as device, \
             patch.object(resources, "legacy_processes_absent", return_value=True), \
             patch.object(resources, "ipv6_listener_absent", return_value=True), \
             patch.object(force, "_listener_absent", return_value=True), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(archive.os, "kill", side_effect=ProcessLookupError):
            proposed = archive.plan(bp, self.roots, "franksim")
            self.assertTrue(proposed["legacy"])
            self.assertTrue(proposed["remount"])
            device.assert_called_with("device")
            device.return_value = False
            with self.assertRaisesRegex(ValueError, "simulator"):
                archive.plan(bp, self.roots, "franksim")
        self.assertTrue(self.record.is_file())

    def test_auth_waits_for_borrowers_and_missing_process_evidence(self):
        directory = self.base / "git"
        (directory / "bp-runs").mkdir(parents=True)
        borrower = directory / "bp-runs/franksim.json"
        borrower.write_text("{}")
        current = dict(self.identity)
        record = dict(identity=self.identity, created=True, run_id="run")
        with patch.object(force, "_metadata_dirs", return_value=[directory]), \
             patch.object(force, "_listener_absent", return_value=True), \
             patch.object(resources, "ipv6_listener_absent", return_value=True), \
             patch.object(resources, "legacy_processes_absent", return_value=False):
            with self.assertRaisesRegex(ValueError, "borrower"):
                archive.legacy_evidence(bp, self.roots, "auth", record, self.root, current, resources, force)
            borrower.unlink()
            with self.assertRaisesRegex(ValueError, "unexplained process"):
                archive.legacy_evidence(bp, self.roots, "auth", record, self.root, current, resources, force)

    def test_approved_archive_preserves_export_and_rejects_second_apply(self):
        git = self.base / "hub-git"
        git.mkdir()
        runs = git / "bp-runs"
        runs.mkdir()
        path = runs / "franksim.json"
        path.write_bytes(self.record.read_bytes())
        export = self.root / "auth-export"
        export.write_text("preserve fixture")
        current = dict(self.identity, device=self.identity["device"] + 1)
        with patch.object(bp, "GIT_DIR", git), patch.object(bp, "RUNS", runs), \
             patch.object(bp, "LOCKS", git / "locks"), patch.object(bp, "IOS_OWNERS", self.base / "ios"), \
             patch.object(bp, "frank_checkout", return_value=self.root), \
             patch.object(bp, "_identity", return_value=current), \
             patch.object(resources, "device_shutdown", return_value=True), \
             patch.object(resources, "legacy_processes_absent", return_value=True), \
             patch.object(resources, "ipv6_listener_absent", return_value=True), \
             patch.object(force, "_listener_absent", return_value=True), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(archive.os, "kill", side_effect=ProcessLookupError), \
             patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
             patch("builtins.print"):
            plan = archive.plan(bp, self.roots, "franksim")
            with patch("builtins.input", return_value="ARCHIVE " + plan["id"]):
                self.assertEqual(archive.apply(bp, self.roots, "franksim", plan["id"]), 0)
                with self.assertRaisesRegex(ValueError, "No safe local record"):
                    archive.apply(bp, self.roots, "franksim", plan["id"])
        self.assertFalse(path.exists())
        self.assertEqual(len(list((git / "bp-archives").glob("franksim-*/record.json"))), 1)
        self.assertEqual(export.read_text(), "preserve fixture")

    def test_changed_launch_approval_never_launches(self):
        report = dict(leases=[], resources=[], shared_evidence=[])
        auth = dict(saved_export=dict(state="present", path="/fixture"), borrowers=[])
        with patch.object(fix, "reset_contract", return_value=dict(status="blocked", blockers=[], actions=[], next_command=None)), \
             patch.object(fix, "launch_evidence", side_effect=[({"blockers":[]}, "old"),
                                                                ({"blockers":[]}, "new")]), \
             patch.object(bp.franksim, "main") as launch, \
             patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
             patch("builtins.input", return_value="LAUNCH old"), patch("builtins.print"):
            from types import SimpleNamespace
            dashboard = SimpleNamespace(collect=lambda *a: report)
            auth_module = SimpleNamespace(evidence=lambda *a: auth)
            with self.assertRaisesRegex(ValueError, "evidence changed"):
                fix.execute_reset(bp, self.roots, dashboard, auth_module)
            launch.assert_not_called()

    def test_reuse_only_never_builds_when_stack_is_missing(self):
        root = self.base / "server"
        root.mkdir()
        (root / "docker-compose.local.yml").touch()
        runtime = dict(compose=root / "docker-compose.local.yml", project="test",
                       postgres_port=54329, api_port=3000)
        with patch.object(bp, "_shared_runtime", return_value=runtime), \
             patch.object(bp, "_read_lease", return_value=None), \
             patch.object(bp, "probe", return_value=("ok", "origin")), \
             patch.object(bp, "is_expected_origin", return_value=True), \
             patch.object(bp, "_identity", return_value=self.identity), \
             patch.object(bp, "_compose_snapshot", return_value=[]), \
             patch.object(bp, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp._service_up("shared", dict(server=root), reuse_only=True), 3)
            execute.assert_not_called()

    def test_rejected_compose_still_explains_health_and_configuration(self):
        root = self.base
        labels = {"com.docker.compose.project": "fixture", "com.docker.compose.service": "postgres",
                  "com.docker.compose.project.config_files": str(root / "docker-compose.yml"),
                  "com.docker.compose.config-hash": "old"}
        metadata = [labels, dict(Running=True, Health=dict(Status="healthy")),
                    {"5432/tcp": [dict(HostIp="127.0.0.1", HostPort="54329")]},
                    [dict(Type="volume", Name="fixture_beerpassport-postgres-data",
                          Destination="/var/lib/postgresql/data")]]
        with patch.object(shared_inspect, "_run", side_effect=["a"*64, "\n".join(map(json.dumps, metadata)),
                                                               "postgres new"]):
            rows = shared_inspect.observe(root, root / "docker-compose.local.yml", "fixture")
        self.assertFalse(rows[0]["config_matches"])
        self.assertTrue(rows[0]["expected_volume"])
        self.assertEqual(rows[0]["loopback_ports"], ["54329"])
        with patch.object(shared_inspect, "_run", return_value=None):
            self.assertIsNone(shared_inspect.observe(root, root / "compose", "fixture"))

    def test_mcp_tooling_requires_host_and_specific_launch_form(self):
        processes = {
            1: (0, "codex", ["codex", "--mcp-launch-cwd", "/checkout"]),
            2: (1, "codex-safe-git-mcp", ["codex-safe-git-mcp"]),
            3: (1, "docker", ["docker", "mcp", "gateway", "run"]),
            4: (3, "docker-mcp", ["docker-mcp", "mcp", "gateway", "run"]),
            5: (1, "uv", ["uv", "tool", "uvx", "mcp-proxy-for-aws@latest"]),
            6: (5, "python", ["python", "/bin/mcp-proxy-for-aws"]),
            7: (1, "node", ["node", "expo", "start"]),
            8: (7, "codex-safe-git-mcp", ["codex-safe-git-mcp"]),
            9: (1, "java", ["java", "-classpath", "fixture", "mcp", "--no-viewer"]),
        }
        def ps(args, **kwargs):
            pid = int(args[args.index("-p") + 1])
            field = args[-1]
            parent, executable, words = processes[pid]
            value = {"ppid=": str(parent), "comm=": executable, "args=": " ".join(words)}[field]
            return subprocess.CompletedProcess(args, 0, value, "")
        with patch.object(resources.subprocess, "run", side_effect=ps):
            for pid in (2, 3, 4, 5, 6, 9):
                self.assertTrue(resources._mcp_tool_process(pid, {}), pid)
            for pid in (7, 8):
                self.assertFalse(resources._mcp_tool_process(pid, {}), pid)

    def test_unknown_checkout_process_reports_pid(self):
        def run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, f"p42\ncnode\nn{self.root}\n", "")
        issues = []
        with patch.object(resources.subprocess, "run", side_effect=run), \
             patch.object(resources, "_mcp_tool_process", return_value=False):
            self.assertFalse(resources.legacy_processes_absent(self.root, issues))
        self.assertIn("Process 42", issues[0])




class SharedLaunchDecisionTests(unittest.TestCase):
    def setUp(self):
        from types import SimpleNamespace
        self.bp = SimpleNamespace(
            _shared_runtime=lambda root: dict(project="local"),
            _read_lease=lambda name: None,
            _peer_shared_snapshot=lambda root: None)
        self.roots = dict(server=Path("/fixture"))
        self.item = dict(project="local", containers=[], reusable=False,
                         ports={"54329": "free", "3000": "free"})

    def decide(self):
        return fix.shared_launch_action(self.bp, self.roots, dict(shared_evidence=[self.item]))

    def test_empty_project_can_start(self):
        self.assertEqual(self.decide(), ("start", None))

    def test_stopped_unowned_and_unknown_are_preserved(self):
        self.item["containers"] = [dict(id="a", running=False)]
        self.assertEqual(self.decide()[0], "blocked")
        self.item["containers"] = None
        self.assertEqual(self.decide()[0], "blocked")

    def test_occupied_ports_block_start(self):
        self.item["ports"]["3000"] = "busy"
        self.assertEqual(self.decide()[0], "blocked")

    def test_verified_peer_can_be_reused(self):
        self.bp._peer_shared_snapshot = lambda root: ("lease", ["verified"])
        self.item["ports"]["3000"] = "busy"
        self.assertEqual(self.decide(), ("reuse", None))

    def test_owned_stopped_project_requires_matching_ids(self):
        self.bp._read_lease = lambda name: dict(identity=dict(
            root="/fixture", revision="r", device=1, inode=2))
        self.bp._identity = lambda *args: dict(root="/fixture", revision="r", device=1, inode=2)
        self.bp._owned_compose_snapshot = lambda *args: [dict(id="a", running=False)]
        self.item["containers"] = [dict(id="a", running=False)]
        self.assertEqual(self.decide(), ("restart", None))
        self.item["containers"] = [dict(id="b", running=False)]
        self.assertEqual(self.decide()[0], "blocked")


class AbandonedSocketTests(unittest.TestCase):
    def test_only_refused_private_bp_socket_is_abandoned(self):
        import socket
        with tempfile.TemporaryDirectory(prefix="bp-sock-", dir="/tmp") as directory:
            path = Path(directory) / "control"
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
                server.bind(str(path))
                server.listen(1)
                self.assertFalse(archive.abandoned_socket(path))
            self.assertTrue(archive.abandoned_socket(path))
            link = Path(directory) / "link"
            link.symlink_to(path)
            self.assertFalse(archive.abandoned_socket(link))


class AuthLaunchEvidenceTests(unittest.TestCase):
    def test_failed_inspection_and_stale_auth_lease_block_launch(self):
        from types import SimpleNamespace
        import bp_auth_recovery as auth_module
        bp = SimpleNamespace(_paired_ios_status=lambda: [], _identity=lambda *a: {"revision": "r"})
        roots = dict(mobile=Path("/fixture"))
        report = dict(leases=[dict(component="auth", hub="fixture", record={})])
        evidence = dict(saved_export=dict(state="present", path="/fixture"),
                        blockers=["Auth evidence is unavailable"])
        with patch.object(fix, "shared_launch_action", return_value=("reuse", None)), \
             patch.object(auth_module, "pending", return_value=False), \
             patch.object(force, "_listener_absent", return_value=True), \
             patch.object(resources, "ipv6_listener_absent", return_value=True):
            data, _ = fix.launch_evidence(bp, roots, report, evidence)
            self.assertIn("Auth evidence is unavailable", data["blockers"])
            self.assertIn("Auth session record is unresolved", data["blockers"])
            evidence["responding"] = False
            evidence["blockers"] = []
            data, _ = fix.launch_evidence(bp, roots, report, evidence)
            self.assertIn("Auth session record is unresolved", data["blockers"])


if __name__ == "__main__":
    unittest.main()
