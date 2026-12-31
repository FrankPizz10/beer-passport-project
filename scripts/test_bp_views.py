"""Focused tests for CLI presentation and read-only evidence."""
import contextlib
import io
import json
import os
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_views as views


class ViewsTests(unittest.TestCase):
    def test_ledger_categories_do_not_promote_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def row(ident, status):
                return f"| {ident} | P1 / M2 | Title | Mobile | — | {status} | Criteria | M | Evidence |\n"
            (root / "LAUNCH_BACKLOG.md").write_text(
                row("D2a", "MERGED — NATIVE QA OPEN") + row("D3a", "DONE") +
                row("BP-101", "HISTORICAL / SUPERSEDED") + row("A4", "BLOCKED") +
                row("D9", "UNRECOGNIZED"))
            (root / "LAUNCH_STATUS.md").write_text("## Next recommended action\n\nReview D2a.\n")
            report = views.launch_progress(root)
            self.assertEqual(report["counts"], dict(recorded_done=1, recorded_merged=1,
                                                   historical=1, open=1, unknown=1))
            self.assertEqual(report["next_action"], "Review D2a.")
            self.assertIn("do not verify deployment", views.launch_text(report))

    def test_missing_ledger_fails_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(OSError):
                views.launch_progress(directory)
            (Path(directory) / "LAUNCH_BACKLOG.md").write_text("No table")
            with self.assertRaises(ValueError):
                views.launch_progress(directory)

    def test_frank_record_does_not_prove_live_session(self):
        lease = {"identity": {"simulator_udid": "abc"}, "state": "running"}
        self.assertIn("device: unknown", views.frank_text(lease, []))
        self.assertIn("device: stale", views.frank_text(lease, [
            {"device": "abc", "owner": "frank", "state": "stale"}]))
        text = views.frank_text(lease, [{"device": "abc", "owner": "frank", "state": "live"}])
        self.assertIn("verified process identity", text)
        self.assertIn("sign-in: unknown", text)
        self.assertIn("unreadable", views.frank_text({"_invalid": True}, []))

    def test_status_does_not_recommend_launch_for_unknown_ownership(self):
        with patch.object(bp.startup, "inspect", return_value={"checkout": "ok"}), \
             patch.object(bp, "_status_server_valid", return_value=True), \
             patch.object(bp, "_read_lease", return_value=None), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp, "_compose_snapshot", return_value=None), \
             patch.object(bp, "_peer_shared_snapshot", return_value=None), \
             patch.object(bp, "auth_ready", return_value=False):
            report = bp._status_report({"hub": Path("/hub"), "server": Path("/server")})
        self.assertEqual(report["readiness"]["shared"], "unknown")
        self.assertEqual(report["readiness"]["launch"], "not verified")
        self.assertIn("Check Docker", report["next_action"])
        self.assertIn("unchecked", bp._human_status(report))

    def test_peer_is_borrowed_and_revision_mismatch_is_stale(self):
        with patch.object(bp.startup, "inspect", return_value={"checkout": "ok"}), \
             patch.object(bp, "_status_server_valid", return_value=True), \
             patch.object(bp, "_read_lease", return_value=None), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp, "_compose_snapshot", return_value=[]), \
             patch.object(bp, "_peer_shared_snapshot", return_value=({"identity": {"revision": "old"}}, [])), \
             patch.object(bp, "_identity", return_value={"revision": "new"}), \
             patch.object(bp, "auth_ready", return_value=True), \
             patch.object(bp.franksim, "account_ready", return_value=False):
            report = bp._status_report({"hub": Path("/hub"), "server": Path("/server")})
        self.assertEqual(report["readiness"]["shared"], "borrowed")
        self.assertEqual(report["readiness"]["backend_revision"], "stale")
        self.assertNotEqual(report["leases"][0]["state"], "owned")

    def test_invalid_checkout_skips_service_probes(self):
        with patch.object(bp.startup, "inspect", return_value={"checkout": "wrong_root"}), \
             patch.object(bp, "_read_lease", return_value=None), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp, "_compose_snapshot") as compose, \
             patch.object(bp, "auth_ready") as auth:
            report = bp._status_report({"hub": Path("/hub"), "server": Path("/server")})
        compose.assert_not_called()
        auth.assert_not_called()
        self.assertEqual(report["readiness"]["shared"], "unknown")

    def test_redirected_status_preserves_legacy_json_lines_and_exit(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            # Keep diagnostics away from the developer's Docker checkout.
            docker = Path(directory) / "docker"
            docker.write_text("#!/bin/sh\nexit 1\n")
            docker.chmod(0o700)
            env = dict(os.environ, BP_HUB_ROOT=str(root), BP_SERVER_ROOT=directory,
                       PATH=directory + os.pathsep + os.environ.get("PATH", ""))
            result = subprocess.run([str(root / "bp"), "status", "--jsonl"], cwd=root, env=env,
                                    capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(rows[0]["project"], "hub")
        self.assertEqual([row["component"] for row in rows[1:6]],
                         ["shared", "auth", "mobile", "admin", "franksim"])
        self.assertIn("Frank simulator readiness", result.stderr)

    def test_status_json_is_one_object(self):
        output = io.StringIO()
        report = {"checkout": {"checkout": "ok"}, "schema_version": 1}
        with patch.object(bp, "_status_report", return_value=report), contextlib.redirect_stdout(output):
            self.assertEqual(bp.main(["status", "--json"]), 0)
        self.assertEqual(json.loads(output.getvalue()), report)

    def test_explicit_json_and_legacy_frank_stream(self):
        for args in (["franksim", "status", "--json"], ["franksim", "status", "--jsonl"]):
            output = io.StringIO()
            with patch.object(bp, "_read_lease", return_value={"state": "running"}), \
                 patch.object(bp, "_paired_ios_status", return_value=[]), \
                 contextlib.redirect_stdout(output):
                self.assertEqual(bp.main(args), 0)
            data = json.loads(output.getvalue())
            if "--json" in args:
                self.assertEqual(data["schema_version"], 1)
                self.assertEqual(data["session_health"], "unknown")
            else:
                self.assertEqual(data["component"], "franksim")

    def test_help_and_guide_never_dispatch(self):
        for command in views.HELP:
            text = views.help_text(command)
            self.assertIn("Examples:", text)
            self.assertIn("Effects:", text)
        output = io.StringIO()
        self.assertEqual(views.guide(io.StringIO("1\n"), output), 0)
        self.assertIn("Examples:", output.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp.main(["guide"]), 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bp.main(["up", "--help"]), 0)


if __name__ == "__main__":
    unittest.main()
