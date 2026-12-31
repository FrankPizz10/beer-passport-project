"""Focused lifecycle and archival regression tests. No live services are used."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import bp_cli as bp
import bp_auth_recovery as auth
import bp_archive as archive
import bp_resources as resources


class ReviewRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.roots = dict(mobile=self.root / "mobile", server=self.root / "server",
                          admin=self.root / "admin", hub=self.root / "hub")
        self.roots["mobile"].mkdir()
        self.state = dict(working=str(self.root / "bp-auth-backups" / "r" / "working"),
                          backup=str(self.root / "bp-auth-backups" / "r" / "export"),
                          root=str(self.roots["mobile"]), hub=str(self.root),
                          previous_pointer_hash=None, original_run_id="old")
        for key in ("working", "backup"):
            directory = Path(self.state[key])
            directory.mkdir(parents=True)
            (directory / "firebase-export-metadata.json").write_text("{}")
        self.common = patch.object(bp, "COMMON_GIT_DIR", self.root)
        self.common.start()
        self.addCleanup(self.common.stop)

    def test_manager_failure_preserves_previous_pointer_and_backup(self):
        auth._write_private(self.root / "bp-auth-recovery.json", dict(working="previous"))
        previous = (self.root / "bp-auth-recovery.json").read_bytes()
        auth._write_private(auth.pending_path(bp), self.state)
        def spawn(args, **kwargs):
            Path(args[3]).write_text(json.dumps(dict(reason="Firebase configuration was rejected")))
            manager = Mock(pid=42)
            manager.poll.return_value = 126
            return manager
        with patch.object(auth.subprocess, "Popen", side_effect=spawn), \
             patch.object(auth, "process", return_value=None), \
             patch.object(bp, "HUB", self.root), patch.object(bp, "ENV_KEYS", {k: k for k in self.roots}):
            with self.assertRaisesRegex(ValueError, "configuration was rejected"):
                auth.launch_replacement(bp, self.roots, self.state)
        self.assertEqual((self.root / "bp-auth-recovery.json").read_bytes(), previous)
        self.assertTrue(Path(self.state["backup"]).is_dir())
        self.assertTrue(auth.pending_path(bp).exists())

    def test_unrelated_listener_never_counts_as_ready(self):
        manager = Mock(pid=42)
        manager.poll.return_value = None
        status = self.root / "status.json"
        status.write_text(json.dumps(dict(ready=True, manager_pid=42)))
        record = dict(manager_pid=42, state="running", identity=dict(root=str(self.roots["mobile"])))
        with patch.object(bp, "_read_lease", return_value=record), \
             patch.object(auth, "bp_dashboard_manager", return_value=True), \
             patch.object(auth, "listener", return_value=dict(pid=99)), \
             patch.object(auth, "descendant", return_value=False), \
             patch.object(bp, "auth_ready", return_value=True):
            self.assertFalse(auth.replacement_ready(bp, self.roots, manager, self.root / "status.json"))
        record["manager_pid"] = 99
        with patch.object(bp, "_read_lease", return_value=record):
            self.assertFalse(auth.replacement_ready(bp, self.roots, manager, self.root / "status.json"))

    def test_verified_replacement_publishes_only_after_ready(self):
        auth._write_private(auth.pending_path(bp), self.state)
        manager = Mock(pid=42)
        manager.poll.return_value = None
        with patch.object(auth.subprocess, "Popen", return_value=manager), \
             patch.object(auth, "process", return_value=dict(started="birth")), \
             patch.object(auth, "replacement_ready", return_value=True), \
             patch.object(bp, "HUB", self.root), patch.object(bp, "ENV_KEYS", {k: k for k in self.roots}), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(auth.launch_replacement(bp, self.roots, self.state), 0)
        self.assertEqual(auth.recovery_import(bp), Path(self.state["working"]).resolve())
        self.assertFalse(auth.pending_path(bp).exists())
        self.assertTrue(Path(self.state["backup"]).is_dir())

    def test_shutdown_failure_keeps_previous_state_and_pending_backup(self):
        previous = self.root / "bp-auth-recovery.json"
        auth._write_private(previous, dict(working="old"))
        old = previous.read_bytes()
        p = dict(id="plan", blockers=[], controller=dict(run_id="old"), endpoint="local",
                 responding=True, process=None, saved_export={}, borrowers=[])
        with patch.object(auth, "evidence", return_value=p), \
             patch.object(auth, "backup", return_value=Path(self.state["backup"])), \
             patch.object(auth, "prepare_working_export", return_value=Path(self.state["working"])), \
             patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_service_down_owned_locked", return_value=3), \
             patch.object(auth.sys.stdin, "isatty", return_value=True), \
             patch.object(auth.sys.stdout, "isatty", return_value=True), \
             patch("builtins.input", return_value="REPAIR plan"):
            with self.assertRaisesRegex(ValueError, "shutdown failed"):
                auth.apply(bp, self.roots, "plan")
        self.assertEqual(previous.read_bytes(), old)
        self.assertTrue(auth.pending_path(bp).is_file())

    def test_export_output_is_drained_and_only_category_is_retained(self):
        output = io.BytesIO(b"secret account data\nError importing data\nmore output\n")
        result = []
        bp._drain_auth_output(output, result)
        self.assertEqual(result, ["import failed"])
        self.assertTrue(output.closed)
        self.assertNotIn("secret", auth._failure_category("secret " + result[0]))

    def test_readiness_requires_completed_import_message(self):
        ready = Mock()
        bp._drain_auth_output(io.BytesIO(b"Auth starting\nAll emulators ready!\nAll emulators ready!\n"), [], ready)
        ready.assert_called_once()
        ready.reset_mock()
        bp._drain_auth_output(io.BytesIO(b"Auth starting\n"), [], ready)
        ready.assert_not_called()

    def test_clean_restart_uses_published_export_and_export_on_exit(self):
        auth.publish_working_export(bp, Path(self.state["working"]))
        self.assertEqual(auth.recovery_import(bp), Path(self.state["working"]).resolve())
        self.assertTrue((Path(self.state["backup"]) / "firebase-export-metadata.json").is_file())
        for _ in range(2):
            working = auth.recovery_import(bp)
            command = bp._auth_command("firebase", working, True)
            self.assertEqual(command[command.index("--import") + 1], str(working))
            self.assertEqual(command[command.index("--export-on-exit") + 1], str(working))
        with self.assertRaisesRegex(ValueError, "metadata"):
            bp._auth_command("firebase", self.root / "missing", True)
        # The stop path signals the CLI before its children so export can finish.
        proc = Mock(pid=42)
        proc.poll.return_value = None
        with patch.object(bp.os, "getpgid", return_value=42), patch.object(bp.os, "killpg") as kill:
            self.assertTrue(bp._stop_auth_exporter(proc))
            kill.assert_not_called()
            proc.send_signal.assert_called_once()

    def test_archive_checks_nonstandard_ports_and_process_groups(self):
        root = self.roots["mobile"]
        (root / "package.json").write_text("{}")
        (root / "scripts").mkdir()
        (root / "scripts/ios-simulator.sh").write_text("fixture")
        identity = dict(root=str(root), revision="rev", device=1, inode=2, metro_port="18999")
        path = self.root / "mobile.json"
        recorded = resources.configuration(root, "mobile", identity)
        recorded["child"] = dict(pid=12, pgid=12, started="birth")
        path.write_text(json.dumps(dict(identity=identity, manager_pid=10, socket="/missing/socket",
                                        resource_evidence=recorded)))
        with patch.object(bp, "_lease_path", return_value=path), \
             patch.object(bp, "validate_repo", return_value=0), patch.object(bp, "_identity", return_value=identity), \
             patch("bp_archive.os.kill", side_effect=ProcessLookupError), \
             patch.object(resources, "ipv6_listener_absent", return_value=True), \
             patch.object(resources, "group_absent", return_value=True), \
             patch.object(resources, "checkout_cwds_absent", return_value=True), \
             patch("bp_force._simulators_absent", return_value=True), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch("bp_force._listener_absent", side_effect=lambda port: port != 18999) as absent:
            with self.assertRaisesRegex(ValueError, "listeners"):
                archive.plan(bp, self.roots, "mobile")
            absent.assert_called_with(18999)
            with patch("bp_force._listener_absent", return_value=True):
                self.assertEqual(archive.plan(bp, self.roots, "mobile")["ports"], [18999])
                with patch.object(resources, "group_absent", return_value=False):
                    with self.assertRaisesRegex(ValueError, "process group"):
                        archive.plan(bp, self.roots, "mobile")
                (root / "package.json").write_text('{"changed":true}')
                with self.assertRaisesRegex(ValueError, "configuration changed"):
                    archive.plan(bp, self.roots, "mobile")

    def test_changed_resume_plan_does_not_start(self):
        with patch.object(auth, "resume_plan", side_effect=[(self.state, "old", "start"),
                                                            (self.state, "new", "start")]), \
             patch.object(auth.sys.stdin, "isatty", return_value=True), \
             patch.object(auth.sys.stdout, "isatty", return_value=True), \
             patch("builtins.input", return_value="RESUME old"), \
             patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
             patch.object(auth, "launch_replacement") as launch:
            with self.assertRaisesRegex(ValueError, "changed"):
                auth.resume(bp, self.roots, "old")
            launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
