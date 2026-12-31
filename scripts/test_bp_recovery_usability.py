"""Recovery guidance and evidence checks using isolated local fixtures."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_archive as archive
import bp_auth_recovery as auth
import bp_fix as fix
import bp_resources as resources


class RecoveryUsabilityTests(unittest.TestCase):
    def test_cross_worktree_command_uses_current_cli(self):
        with tempfile.TemporaryDirectory(prefix="bp owner ") as tmp:
            hub = Path(tmp)
            (hub / "bp").touch()
            (hub / ".git").touch()
            lease = dict(hub=str(hub), here=False)
            command = fix.owner_command(lease, "./bp fix archive auth --plan")
            self.assertIn("--owner-hub '", command)
            self.assertTrue(command.endswith("fix archive auth --plan"))
            (hub / "bp").unlink()
            self.assertIn("unavailable", fix.owner_command(lease, "./bp fix archive auth --plan"))

    def test_owner_selector_end_to_end(self):
        with tempfile.TemporaryDirectory(prefix="bp fixture ") as tmp:
            base = Path(tmp).resolve()
            hub, peer, mobile = base / "hub", base / "peer", base / "mobile"
            hub.mkdir()
            mobile.mkdir()
            source = Path(__file__).resolve().parents[1]
            shutil.copy(source / "bp", hub / "bp")
            shutil.copytree(source / "scripts", hub / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            def git(root, *args):
                return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()
            for root, remote in ((hub, "beer-passport-project"), (mobile, "beer-passport")):
                git(root, "init", "-b", "main")
                git(root, "remote", "add", "origin", "https://github.com/FrankPizz10/" + remote + ".git")
                git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit", "--allow-empty", "-m", "fixture")
            git(hub, "worktree", "add", "--detach", str(peer), "HEAD")
            metadata = Path((peer / ".git").read_text().strip().removeprefix("gitdir: "))
            runs = metadata / "bp-runs"
            runs.mkdir()
            stat = mobile.stat()
            record = dict(identity=dict(root=str(mobile), revision=git(mobile, "rev-parse", "HEAD"),
                                        device=stat.st_dev, inode=stat.st_ino))
            (runs / "auth.json").write_text(json.dumps(record))
            env = dict(os.environ, BP_MOBILE_ROOT=str(mobile))
            command = [sys.executable, "-B", str(hub / "bp"), "--owner-hub", str(peer),
                       "fix", "archive", "auth", "--plan"]
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertIn("No recorded resource evidence", result.stderr)
            self.assertTrue((runs / "auth.json").exists())
            command[4] = str(base / "missing")
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Owning hub", result.stderr)

    def test_archive_allows_git_advance_but_rejects_replaced_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text("{}")
            (root / "scripts").mkdir()
            (root / "scripts/ios-simulator.sh").write_text("fixture")
            identity = dict(root=str(root), revision="old", device=1, inode=2, metro_port="18999")
            recorded = resources.configuration(root, "mobile", identity)
            recorded["child"] = dict(pid=12, pgid=12, started="birth")
            path = root / "lease.json"
            path.write_text(json.dumps(dict(identity=identity, manager_pid=10, socket="/missing/socket",
                                            resource_evidence=recorded)))
            with patch.object(bp, "_lease_path", return_value=path), patch.object(bp, "validate_repo", return_value=0), \
                 patch.object(bp, "_identity", return_value=dict(identity, revision="new")), \
                 patch.object(archive.os, "kill", side_effect=ProcessLookupError), \
                 patch.object(resources, "ipv6_listener_absent", return_value=True), \
                 patch.object(resources, "group_absent", return_value=True), \
                 patch.object(resources, "checkout_cwds_absent", return_value=True), \
                 patch("bp_force._simulators_absent", return_value=True), \
                 patch("bp_force._listener_absent", return_value=True), \
                 patch.object(bp, "_paired_ios_status", return_value=[]):
                self.assertEqual(archive.plan(bp, dict(mobile=root), "mobile")["ports"], [18999])
                with patch.object(bp, "_identity", return_value=dict(identity, inode=3)):
                    with self.assertRaisesRegex(ValueError, "inode"):
                        archive.plan(bp, dict(mobile=root), "mobile")
                (root / "package.json").write_text('{"changed":true}')
                with self.assertRaisesRegex(ValueError, "configuration changed"):
                    archive.plan(bp, dict(mobile=root), "mobile")

    def test_docker_failure_is_unknown_and_sanitized(self):
        diagnostics = []
        result = subprocess.CompletedProcess([], 1, "", "permission denied secret-value")
        with patch.object(bp.subprocess, "run", return_value=result):
            self.assertIsNone(bp._compose_snapshot(Path("."), Path("compose.yml"), "test",
                                                   diagnostics=diagnostics))
        self.assertIn("Docker access was denied", diagnostics[0])
        self.assertNotIn("secret-value", diagnostics[0])

    def test_denied_port_probe_is_unknown(self):
        with patch.object(bp.socket, "socket", side_effect=PermissionError):
            self.assertEqual(bp._port_state(9099), "unknown")

    def test_stale_borrower_blocks_auth_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runs = root / "bp-runs"
            runs.mkdir()
            (runs / "auth.json").write_text(json.dumps(dict(manager_pid=100, identity=dict(root=str(root)))))
            (runs / "franksim.json").write_text(json.dumps(dict(manager_pid=101, state="running", identity={})))
            with patch.object(bp, "GIT_DIR", root), patch.object(bp, "COMMON_GIT_DIR", root), \
                 patch.object(bp, "IOS_OWNERS", root / "missing"), \
                 patch.object(bp, "_paired_ios_status", return_value=[]), \
                 patch.object(bp, "auth_ready", return_value=False), \
                 patch.object(auth, "bp_force_dirs", return_value=[root]), \
                 patch.object(auth, "listener", return_value=None), patch.object(auth, "process", return_value=None), \
                 patch.object(auth, "pid_state", return_value="PID exited"), \
                 patch.object(auth, "bp_dashboard_manager", return_value=False), \
                 patch.object(auth, "recovery_import", return_value=None), \
                 patch("bp_force._listener_absent", return_value=True), \
                 patch("bp_force._simulators_absent", return_value=True):
                evidence = auth.evidence(bp, dict(mobile=root))
            self.assertIn("Active or unresolved borrowers exist", evidence["blockers"])
            self.assertEqual(evidence["borrowers"][0]["pid_state"], "PID exited")
            self.assertFalse(evidence["responding"])

    def test_auth_without_listener_never_offers_reuse(self):
        p = dict(id="plan", endpoint="local", responding=False, process=None, controller=dict(hub="/hub"),
                 manager=None, saved_export=dict(state="present", path="/export"),
                 borrowers=[dict(component="franksim", state="stale")],
                 blockers=["Auth listener is not verified"])
        text = auth.describe(p)
        self.assertIn("Listener: not verified", text)
        self.assertIn("franksim", text)
        self.assertIn("/export", text)
        report = dict(auth_evidence=p, leases=[dict(component="auth", here=True, hub="/hub")])
        text = fix.repair_plan(report, "auth")
        self.assertIn("No restart is offered", text)
        self.assertNotIn("Reuse", text)

    def test_changed_archive_evidence_never_moves_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record"
            path.write_text("preserve")
            with patch.object(archive, "plan", side_effect=[dict(id="old"), dict(id="new")]), \
                 patch.object(sys.stdin, "isatty", return_value=True), \
                 patch.object(sys.stdout, "isatty", return_value=True), \
                 patch("builtins.input", return_value="ARCHIVE old"), \
                 patch.object(bp, "_paired_ios_guard", return_value=contextlib.nullcontext()), \
                 patch.object(bp, "_component_lock", return_value=contextlib.nullcontext()):
                with self.assertRaisesRegex(ValueError, "changed"):
                    archive.apply(bp, {}, "auth", "old")
            self.assertEqual(path.read_text(), "preserve")


if __name__ == "__main__":
    unittest.main()
