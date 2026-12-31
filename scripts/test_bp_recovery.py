"""Regression coverage for local image evidence and conservative recovery."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_provenance as image
import bp_auth_recovery as auth
import bp_archive as archive
import bp_fix


class ImageTests(unittest.TestCase):
    def test_matching_dirty_different_untracked_and_unexpected(self):
        iid = "sha256:" + "a" * 64
        expected = dict(sha="b" * 40, dirty=True, fingerprint="c" * 64)
        meta = dict(id=iid, created="2026-01-01", sha=expected["sha"], dirty="true",
                    fingerprint=expected["fingerprint"])
        with patch.object(image, "_json_command", side_effect=[iid, meta]):
            self.assertEqual(image.inspect(Path("."), "container", expected)["state"], "matching")
        with patch.object(image, "_json_command", side_effect=[iid, meta]):
            self.assertEqual(image.inspect(Path("."), "container", dict(expected, dirty=False))["state"], "different")
        with patch.object(image, "_json_command", side_effect=[iid, dict(meta, fingerprint="")]):
            self.assertEqual(image.inspect(Path("."), "container", expected)["state"], "untracked")
        with patch.object(image, "_json_command", side_effect=[iid, dict(meta, id="other")]):
            self.assertEqual(image.inspect(Path("."), "container", expected)["state"], "unexpected")
        with patch.object(image, "_json_command", return_value=None):
            self.assertEqual(image.inspect(Path("."), "container", expected)["state"], "unexpected")

    def test_build_requires_complete_input_evidence(self):
        with patch.object(image, "inputs", return_value=None):
            with self.assertRaises(ValueError):
                image.build_environment(Path("."))
        data = dict(sha="a" * 40, dirty=True, fingerprint="b" * 64)
        with patch.object(image, "inputs", return_value=data):
            env = image.build_environment(Path("."))
            self.assertEqual(env["VCS_REF"], data["sha"])
            self.assertEqual(env["BP_BUILD_DIRTY"], "true")


class RecoveryTests(unittest.TestCase):
    def test_changed_or_blocked_auth_plan_never_backs_up_or_stops(self):
        for evidence in (dict(id="changed", blockers=[]), dict(id="old", blockers=["borrower"])):
            with patch.object(auth, "evidence", return_value=evidence), \
                 patch.object(auth, "backup") as backup, patch.object(bp, "_service_down_owned_locked") as stop:
                with self.assertRaises(ValueError):
                    auth.apply(bp, {}, "old")
                backup.assert_not_called()
                stop.assert_not_called()

    def test_failed_backup_never_stops(self):
        p = dict(id="old", blockers=[], endpoint="local", responding=True, process=None,
                 controller=None, saved_export={}, borrowers=[])
        with patch.object(auth, "evidence", return_value=p), \
             patch.object(auth, "backup", side_effect=ValueError("backup failed")), \
             patch.object(auth.sys.stdin, "isatty", return_value=True), \
             patch.object(auth.sys.stdout, "isatty", return_value=True), \
             patch("builtins.input", return_value="REPAIR old"), \
             patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_service_down_owned_locked") as stop:
            with self.assertRaisesRegex(ValueError, "backup failed"):
                auth.apply(bp, {}, "old")
            stop.assert_not_called()

    def test_changed_evidence_after_backup_preserves_service(self):
        p = dict(id="old", blockers=[], endpoint="local", responding=True, process=None,
                 controller=None, saved_export={}, borrowers=[])
        with patch.object(auth, "evidence", side_effect=[p, p, dict(p, id="new")]), \
             patch.object(auth, "backup", return_value=Path("/private/backup")), \
             patch.object(auth.sys.stdin, "isatty", return_value=True), \
             patch.object(auth.sys.stdout, "isatty", return_value=True), \
             patch("builtins.input", return_value="REPAIR old"), \
             patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
             patch.object(bp, "_service_down_owned_locked") as stop:
            with self.assertRaisesRegex(ValueError, "changed during backup"):
                auth.apply(bp, {}, "old")
            stop.assert_not_called()

    def test_backup_failure_preserves_service_and_uses_private_directory(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(bp, "COMMON_GIT_DIR", root), \
                 patch.object(auth, "_export_live", side_effect=OSError("failed")):
                with self.assertRaises(ValueError):
                    auth.backup(bp, {"mobile": root})
            self.assertEqual((root / "bp-auth-backups").stat().st_mode & 0o077, 0)

    def test_orphan_cannot_be_archived_and_stale_record_requires_absence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / "mobile.json"
            path.write_text(json.dumps(dict(manager_pid=123, identity={})))
            with patch.object(bp, "_lease_path", return_value=path), patch.object(os, "kill"):
                with self.assertRaisesRegex(ValueError, "orphaned"):
                    archive.plan(bp, {}, "mobile")
            with patch.object(bp, "_lease_path", return_value=path), \
                 patch.object(os, "kill", side_effect=ProcessLookupError), \
                 patch("bp_force._listener_absent", return_value=False):
                with self.assertRaisesRegex(ValueError, "listeners"):
                    archive.plan(bp, {}, "mobile")
            with patch.object(bp, "_lease_path", return_value=path), \
                 patch.object(os, "kill", side_effect=ProcessLookupError), \
                 patch("bp_force._listener_absent", return_value=True), \
                 patch("bp_force._simulators_absent", return_value=True), \
                 patch.object(bp, "_paired_ios_status", return_value=[]):
                self.assertTrue(archive.plan(bp, {}, "mobile")["id"])
            self.assertTrue(path.exists())

    def test_active_borrower_blocks_auth_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            runs = root / "bp-runs"
            runs.mkdir()
            (runs / "auth.json").write_text(json.dumps(dict(manager_pid=10, identity=dict(root=str(root)))))
            (runs / "mobile.json").write_text(json.dumps(dict(manager_pid=11, identity={})))
            with patch.object(auth, "bp_force_dirs", return_value=[root]), \
                 patch.object(bp, "GIT_DIR", root), patch.object(bp, "COMMON_GIT_DIR", root), \
                 patch.object(bp, "IOS_OWNERS", root / "absent"), \
                 patch.object(bp, "_paired_ios_status", return_value=[]), \
                 patch.object(bp, "auth_ready", return_value=True), \
                 patch.object(auth, "listener", return_value=dict(pid=10)), \
                 patch.object(auth, "process", return_value=dict(pid=10)), \
                 patch.object(auth, "descendant", return_value=True), \
                 patch.object(auth, "bp_dashboard_manager", return_value=True), \
                 patch("bp_force._simulators_absent", return_value=True), \
                 patch("bp_force._listener_absent", return_value=True):
                evidence = auth.evidence(bp, dict(mobile=root))
                self.assertIn("Active or unresolved borrowers exist", evidence["blockers"])
                self.assertEqual(evidence["borrowers"][0]["component"], "mobile")

    def test_live_backup_is_validated_without_exposing_accounts(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def export(target):
                directory = target / "auth_export"
                directory.mkdir(parents=True)
                (target / "firebase-export-metadata.json").write_text(
                    json.dumps(dict(auth=dict(path="auth_export"))))
                (directory / "accounts.json").write_text('{"users":[]}')
                (directory / "config.json").write_text('{}')
            with patch.object(bp, "COMMON_GIT_DIR", root), patch.object(auth, "_export_live", side_effect=export):
                target = auth.backup(bp, {})
                self.assertTrue((target / "auth_export/accounts.json").is_file())
                self.assertEqual(target.parent.stat().st_mode & 0o077, 0)

    def test_recovered_auth_stops_cli_before_children(self):
        from unittest.mock import Mock
        import signal
        proc = Mock(pid=42)
        proc.poll.return_value = None
        with patch.object(bp.os, "getpgid", return_value=42), patch.object(bp.os, "killpg") as kill_group:
            self.assertTrue(bp._stop_auth_exporter(proc))
            proc.send_signal.assert_called_once_with(signal.SIGINT)
            kill_group.assert_not_called()
        proc.poll.return_value = 0
        self.assertFalse(bp._stop_auth_exporter(proc))

    def test_recovery_working_export_preserves_original_and_is_shared(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            backup = root / "bp-auth-backups" / "recovery" / "export"
            backup.mkdir(parents=True)
            (backup / "firebase-export-metadata.json").write_text("{}")
            with patch.object(bp, "COMMON_GIT_DIR", root):
                working = auth.prepare_working_export(bp, backup)
                auth.publish_working_export(bp, working)
                self.assertEqual(auth.recovery_import(bp), working.resolve())
                (working / "firebase-export-metadata.json").write_text('{"updated":true}')
                self.assertEqual((backup / "firebase-export-metadata.json").read_text(), "{}")

    def test_archive_changed_record_never_moves_it(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "record.json"
            path.write_text("original")
            with patch.object(archive, "plan", return_value=dict(id="new")):
                with self.assertRaisesRegex(ValueError, "changed"):
                    archive.apply(bp, {}, "mobile", "old")
            self.assertEqual(path.read_text(), "original")

    def test_worklist_distinguishes_orphan_and_stale(self):
        report = dict(leases=[dict(component="auth", hub="hub", verified=False, container_match=False, record=dict(manager_pid=1))],
                      resources=[], issues=[])
        with patch.object(bp_fix, "_record_exited", return_value=False):
            self.assertIn("Orphan or conflict", bp_fix.summary(report))
        with patch.object(bp_fix, "_record_exited", return_value=True):
            self.assertIn("Stale record", bp_fix.summary(report))


if __name__ == "__main__":
    unittest.main()
