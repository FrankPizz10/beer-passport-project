"""Regression tests for action guidance, repair plans and confirmed shutdown."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_dashboard as dashboard
import bp_fix
import bp_force


def report():
    resources = [
        dict(name=n, state=s, owner=o, access=a, port="1")
        for n, s, o, a in (
            ("PostgreSQL", "Running", "Other hub", "Borrowable"),
            ("Backend API", "Running", "Other hub", "Borrowable"),
            ("Auth Emulator", "Ready", "Stale record", "Reuse"),
            ("Frank iOS", "Live lease", "Frank", "Owned here"),
            ("Codex iOS", "No lease", "—", "—"),
            ("Admin", "No lease", "—", "—"))]
    return dict(resources=resources, leases=[], branches=[], borrowers=[], issues=[])


class GuidanceTests(unittest.TestCase):
    def test_running_frank_and_healthy_auth_with_stale_controller(self):
        actions = {cmd: (state, why) for cmd, state, why in dashboard.actions(report())}
        self.assertEqual(actions["./bp franksim"][0], "Already running")
        self.assertEqual(actions["./bp franksim stop"][0], "Eligible")
        self.assertEqual(actions["./bp up auth"][0], "Reuse")
        self.assertEqual(actions["./bp down --owned shared"][0], "Blocked")

    def test_fix_is_read_only_and_explains_repair_boundary(self):
        r = report()
        with patch.object(dashboard, "collect", return_value=r), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["fix", "inspect", "auth"]), 0)
            self.assertEqual(bp.main(["fix", "repair", "auth", "--plan"]), 0)
            self.assertEqual(bp.main(["fix", "repair", "auth", "--apply"]), 2)
        self.assertIn("Automatic lease repair is not supported", out.getvalue())
        self.assertIn("Compatible reuse", bp_fix.inspect(r, "auth"))

    def test_conflict_and_partial_evidence_do_not_claim_ready(self):
        r = report()
        r["resources"][2].update(state="Conflict", access="Preserve")
        r["resources"][3].update(state="Unknown", access="Preserve")
        actions = {cmd: state for cmd, state, _ in dashboard.actions(r)}
        self.assertEqual(actions["./bp up auth"], "Blocked")
        self.assertNotEqual(actions["./bp franksim"], "Already running")
        self.assertEqual(actions["./bp franksim stop"], "Blocked")


class ForceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.identity = dict(root=str(self.root), revision="rev", device=1, inode=2,
                             compose_project="beerpassport-local", containers=["a"*64, "b"*64])
        self.lease = dict(created=True, run_id="run", identity=self.identity)
        self.snapshot = [dict(id=c*64, running=True, config_identity="current") for c in "ab"]
        self.roots = dict(server=self.root)

    def test_plan_requires_exact_owned_identity_and_current_config(self):
        with patch.object(bp, "_status_server_valid", return_value=True), \
             patch.object(bp, "_read_lease", return_value=self.lease), \
             patch.object(bp, "_identity", return_value=self.identity), \
             patch.object(bp, "_owned_compose_snapshot", return_value=self.snapshot), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp, "IOS_OWNERS", self.root / "missing"), \
             patch.object(dashboard, "_hub_dirs", return_value=[(bp.GIT_DIR, self.root)]):
            p = bp_force.plan(bp, self.roots)
            self.assertEqual(p["running"], ["a"*64, "b"*64])
            self.snapshot[0]["config_identity"] = "recognized-legacy-postgres"
            with self.assertRaises(ValueError):
                bp_force.plan(bp, self.roots)

    def test_no_execution_without_interactive_confirmation(self):
        p = dict(id="abc", project="project", ids=["a"], running=["a"], borrowers=[], devices=[], reservations=0)
        with patch.object(bp_force, "plan", return_value=p), \
             patch.object(bp_force.sys.stdin, "isatty", return_value=False), \
             patch.object(bp, "_stop_compose_ids") as stop, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_force.main(bp, self.roots, ["--execute", "abc"]), 3)
            stop.assert_not_called()

    def test_changed_plan_never_stops_and_confirmed_plan_stops_exact_ids(self):
        p = dict(id="abc", project="project", ids=["a"], running=["a"], borrowers=[], devices=[], reservations=0)
        for changed in (True, False):
            with self.subTest(changed=changed), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), \
                 patch.object(bp_force, "plan", side_effect=[p, dict(p, id="different") if changed else p]), \
                 patch.object(bp_force.sys.stdin, "isatty", return_value=True), \
                 patch.object(bp_force.sys.stdout, "isatty", return_value=True), \
                 patch("builtins.input", return_value="STOP abc"), \
                 patch.object(bp_force, "admission", return_value=contextlib.nullcontext()), \
                 patch.object(bp, "_component_lock", return_value=contextlib.nullcontext()), \
                 patch.object(bp, "_read_lease", side_effect=[self.lease, dict(self.lease, state="stopping")]), \
                 patch.object(bp, "_write_lease") as write, \
                 patch.object(bp, "_owned_compose_snapshot", return_value=[dict(running=False)]), \
                 patch.object(bp, "_stop_compose_ids", return_value=0) as stop:
                result = bp_force.main(bp, self.roots, ["--execute", "abc"])
                if changed:
                    self.assertEqual(result, 3)
                    stop.assert_not_called()
                    write.assert_not_called()
                else:
                    self.assertEqual(result, 0)
                    stop.assert_called_once_with(self.root, ["a"])
                    self.assertEqual(write.call_args.args[1]["state"], "stopped")


if __name__ == "__main__":
    unittest.main()
