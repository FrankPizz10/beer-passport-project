"""Regression tests for action guidance, repair plans and confirmed shutdown."""
import contextlib
from contextlib import ExitStack
import io
import json
from pathlib import Path
import subprocess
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
            ("Auth Emulator", "Responding", "Stale record", "Reuse candidate"),
            ("Frank iOS", "Live lease", "Frank", "Owned here"),
            ("Codex iOS", "No lease", "—", "—"),
            ("Admin", "No lease", "—", "—"))]
    return dict(resources=resources, leases=[], branches=[], borrowers=[], issues=[])


class GuidanceTests(unittest.TestCase):
    def test_auth_probe_does_not_verify_emulator_response_identity(self):
        class Response(io.BytesIO):
            status = 200
        responses = [Response(b"unverified response"), Response(json.dumps({
            "projectId": "beerpassport-b31d8", "auth": {"host": "127.0.0.1", "port": 9099}
        }).encode())]
        with patch.object(bp.franksim.urllib.request, "urlopen", side_effect=responses):
            self.assertTrue(bp.auth_ready())
        actions = {cmd: (state, why) for cmd, state, why in dashboard.actions(report())}
        self.assertEqual(actions["./bp up auth"][0], "Check at launch")
        self.assertIn("unverified", actions["./bp up auth"][1])

    def test_running_frank_and_healthy_auth_with_stale_controller(self):
        actions = {cmd: (state, why) for cmd, state, why in dashboard.actions(report())}
        self.assertEqual(actions["./bp franksim"][0], "Already running")
        self.assertEqual(actions["./bp franksim stop"][0], "Eligible")
        self.assertEqual(actions["./bp up auth"][0], "Check at launch")
        self.assertIn("compatibility is unverified", actions["./bp up auth"][1])
        self.assertEqual(actions["./bp down --owned shared"][0], "Blocked")

    def test_fix_is_read_only_and_explains_repair_boundary(self):
        r = report()
        with patch.object(dashboard, "collect", return_value=r), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["fix", "inspect", "auth"]), 0)
            self.assertEqual(bp.main(["fix", "repair", "auth", "--plan"]), 0)
            self.assertEqual(bp.main(["fix", "repair", "auth", "--apply"]), 2)
        self.assertIn("Automatic lease repair is not supported", out.getvalue())
        self.assertIn("compatibility and shutdown ownership are unverified", bp_fix.inspect(r, "auth"))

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
        self.snapshot = [dict(id=c*64, service=s, running=True, config_identity="current")
                         for c, s in zip("ab", ("postgres", "api"))]
        self.roots = dict(server=self.root)

    def test_plan_requires_exact_owned_identity_and_current_config(self):
        with patch.object(bp, "_status_server_valid", return_value=True), \
             patch.object(bp, "_read_lease", return_value=self.lease), \
             patch.object(bp, "_identity", return_value=self.identity), \
             patch.object(bp, "_owned_compose_snapshot", return_value=self.snapshot), \
             patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp, "IOS_OWNERS", self.root / "missing"), \
             patch.object(bp_force, "_require_no_dependencies"):
            p = bp_force.plan(bp, self.roots)
            self.assertEqual(p["running"], ["a"*64, "b"*64])
            self.snapshot[0]["config_identity"] = "recognized-legacy-postgres"
            with self.assertRaises(ValueError):
                bp_force.plan(bp, self.roots)

    def test_exact_set_rejects_missing_extra_replaced_and_duplicate_containers(self):
        with patch.object(bp, "_status_server_valid", return_value=True), \
             patch.object(bp, "_read_lease", return_value=self.lease), \
             patch.object(bp, "_identity", return_value=self.identity), \
             patch.object(bp_force, "_require_no_dependencies"):
            for snapshot in (self.snapshot[:1], self.snapshot + [dict(self.snapshot[0], id="c"*64)],
                             [self.snapshot[0], dict(self.snapshot[1], id="c"*64)],
                             [self.snapshot[0], self.snapshot[0]],
                             [self.snapshot[0], dict(self.snapshot[1], service="postgres")]):
                with self.subTest(snapshot=snapshot), patch.object(bp, "_owned_compose_snapshot", return_value=snapshot):
                    with self.assertRaises(ValueError):
                        bp_force.plan(bp, self.roots)

    def test_dependencies_reject_active_and_unresolved_records(self):
        metadata = self.root / "hub.git"
        runs = metadata / "bp-runs"
        runs.mkdir(parents=True)
        owners = self.root / "owners"
        owners.mkdir(mode=0o700)
        with patch.object(bp, "COMMON_GIT_DIR", metadata), patch.object(bp, "GIT_DIR", metadata), \
             patch.object(bp, "IOS_OWNERS", owners), patch.object(bp, "_paired_ios_status", return_value=[]), \
             patch.object(bp_force, "_simulators_absent", return_value=True), \
             patch.object(bp_force, "_listener_absent", return_value=True):
            bp_force._require_no_dependencies(bp)
            for component in ("auth", "mobile", "admin", "franksim"):
                for content in ('{"state":"running"}', "unreadable"):
                    path = runs / f"{component}.json"
                    path.write_text(content)
                    with self.subTest(component=component, content=content), self.assertRaises(ValueError):
                        bp_force._require_no_dependencies(bp)
                    path.unlink()
            peer = metadata / "worktrees" / "peer" / "bp-runs"
            peer.mkdir(parents=True)
            for component in ("auth", "shared"):
                path = peer / f"{component}.json"
                path.write_text("unreadable")
                with self.subTest(peer=component), self.assertRaises(ValueError):
                    bp_force._require_no_dependencies(bp)
                path.unlink()
            reservation = owners / "shared-borrow-test.json"
            reservation.write_text("unreadable")
            with self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)
            reservation.unlink()
            (owners / "device").mkdir()
            with self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)
            (owners / "device").rmdir()
            with patch.object(bp, "_paired_ios_status", return_value=[{"state": "unknown"}]), self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)
            with patch.object(bp_force, "_simulators_absent", return_value=False), self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)
            with patch.object(bp_force, "_listener_absent", return_value=False), self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)
            with patch.object(bp_force, "_listener_absent", side_effect=lambda port: port != 4100), self.assertRaises(ValueError):
                bp_force._require_no_dependencies(bp)

    def test_simulator_inventory_must_be_readable_and_empty(self):
        for output, expected in (('{"devices": {}}', True),
                                 ('{"devices": {"runtime": [{"state": "Booted"}]}}', False),
                                 ('{"devices": null}', False), ('invalid', False)):
            result = subprocess.CompletedProcess([], 0, stdout=output)
            with self.subTest(output=output), patch.object(bp_force.subprocess, "run", return_value=result):
                self.assertEqual(bp_force._simulators_absent(), expected)

    def test_unborrowed_verified_execution_rechecks_and_stops_only_exact_ids(self):
        metadata = self.root / "hub.git"
        metadata.mkdir()
        owners = self.root / "owners"
        owners.mkdir(mode=0o700)
        state = dict(self.lease)
        stopped = False
        def write(component, lease):
            state.update(lease)
        def snapshot(root, identity):
            return [dict(row, running=not stopped) for row in self.snapshot]
        def stop(root, ids):
            nonlocal stopped
            self.assertEqual(ids, self.identity["containers"])
            stopped = True
            return 0
        with ExitStack() as stack:
            for obj, name, value in (
                (bp, "COMMON_GIT_DIR", metadata), (bp, "GIT_DIR", metadata), (bp, "IOS_OWNERS", owners)):
                stack.enter_context(patch.object(obj, name, value))
            for obj, name, kw in (
                (bp, "_status_server_valid", dict(return_value=True)),
                (bp, "_status_server_valid", dict(return_value=True)),
                (bp, "_read_lease", dict(side_effect=lambda _: dict(state))),
                (bp, "_identity", dict(return_value=self.identity)),
                (bp, "_owned_compose_snapshot", dict(side_effect=snapshot)),
                (bp, "_paired_ios_status", dict(return_value=[])),
                (bp, "_write_lease", dict(side_effect=write)),
                (bp, "_stop_compose_ids", dict(side_effect=stop)),
                (bp, "_component_lock", dict(return_value=contextlib.nullcontext())),
                (bp_force, "admission", dict(return_value=contextlib.nullcontext())),
                (bp_force, "_listener_absent", dict(return_value=True)),
                (bp_force, "_simulators_absent", dict(return_value=True)),
                (bp_force.sys.stdin, "isatty", dict(return_value=True)),
            ):
                stack.enter_context(patch.object(obj, name, **kw))
            proposed = bp_force.plan(bp, self.roots)
            dependency = metadata / "bp-runs" / "auth.json"
            dependency.parent.mkdir()
            dependency.write_text("unreadable")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(bp_force.main(bp, self.roots, ["--execute", proposed["id"]]), 3)
            self.assertFalse(stopped)
            dependency.unlink()
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(patch.object(bp_force.sys.stdout, "isatty", return_value=True))
            stack.enter_context(patch("builtins.input", return_value=f"STOP {proposed['id']}"))
            self.assertEqual(bp_force.main(bp, self.roots, ["--execute", proposed["id"]]), 0)
            self.assertTrue(stopped)
            self.assertEqual(state["state"], "stopped")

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
