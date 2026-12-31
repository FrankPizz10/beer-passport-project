"""Dashboard evidence, formatting and dispatch tests without live services."""
import contextlib
from contextlib import ExitStack
import fcntl
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_dashboard as dashboard


class DashboardTests(unittest.TestCase):
    def test_table_color_is_optional_and_alignment_is_stable(self):
        rows = [[("Running", "good"), ("Other hub", "info")], [("Unknown", "warn"), ("—", "muted")]]
        plain = dashboard.table(["State", "Owner"], rows, False)
        colored = dashboard.table(["State", "Owner"], rows, True)
        self.assertNotIn("\033", plain)
        self.assertIn("\033[92mRunning\033[0m", colored)
        import re
        self.assertEqual(re.sub(r"\x1b\[[0-9;]*m", "", colored), plain)

    def test_controller_requires_held_guard_and_matching_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            locks = root / "bp-locks"
            locks.mkdir()
            lock = locks / "mobile.service.lock"
            lease = dict(created=True, run_id="run", manager_pid=123, socket="/tmp/control",
                         session="session", identity=dict(root="/checkout", device=1, inode=2))
            lock.write_text(json.dumps(dict(run_id="run", manager_pid=123)))
            with patch.object(bp, "_pid_exists", return_value=True):
                self.assertFalse(dashboard._manager_matches(root, "mobile", lease, bp))
                with lock.open("r+") as stream:
                    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.assertTrue(dashboard._manager_matches(root, "mobile", lease, bp))
                    self.assertFalse(dashboard._manager_matches(root, "mobile", dict(lease, run_id="other"), bp))
                    self.assertFalse(dashboard._manager_matches(root, "mobile", dict(lease, socket=None), bp))

    def test_missing_docker_and_unknown_devices_do_not_grant_rights(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            roots = dict.fromkeys(("hub", "mobile", "server", "admin"), root)
            with patch.object(dashboard, "_hub_dirs", side_effect=lambda _: iter([(root, root)])), \
                 patch.object(bp, "GIT_DIR", root), patch.object(bp, "IOS_OWNERS", root / "missing"), \
                 patch.object(bp, "_paired_ios_status", return_value=[{"state": "unknown"}]), \
                 patch.object(bp, "_status_server_valid", return_value=True), \
                 patch.object(bp, "_compose_snapshot", return_value=None), \
                 patch.object(bp, "auth_ready", return_value=False), patch.object(bp, "_port_state", return_value="free"), \
                 patch.object(bp.startup, "inspect", return_value=dict(checkout="ok", branch="feature", dirty=False)):
                report = dashboard.collect(bp, roots)
            self.assertEqual(report["resources"][0]["state"], "Unknown")
            self.assertEqual(report["resources"][0]["access"], "Preserve")
            text = dashboard.render(report)
            self.assertIn("Issues", text)
            self.assertIn("Docker inspection", text)
            self.assertIn("Unknown", text)
            self.assertIn("no inherent owner", text)

    def test_shared_peer_lease_requires_exact_container_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runs = root / "bp-runs"
            runs.mkdir()
            identity = dict(root=str(root.resolve()), containers=["pg", "api"], compose_project="beerpassport-local",
                            revision="rev", device=1, inode=2)
            (runs / "shared.json").write_text(json.dumps(dict(created=True, identity=identity)))
            roots = dict.fromkeys(("hub", "mobile", "server", "admin"), root)
            snapshot = [dict(id="pg", service="postgres", running=True, health="healthy", config_identity="current"),
                        dict(id="api", service="api", running=True, health="none", config_identity="current")]
            with patch.object(dashboard, "_hub_dirs", side_effect=lambda _: iter([(root, root)])), \
                 patch.object(bp, "GIT_DIR", root), patch.object(bp, "IOS_OWNERS", root / "missing"), \
                 patch.object(bp, "_paired_ios_status", return_value=[]), \
                 patch.object(bp, "_status_server_valid", return_value=True), \
                 patch.object(bp, "_compose_snapshot", side_effect=[snapshot, [
                     dict(id="old-pg", service="postgres", running=False),
                     dict(id="old-api", service="api", running=False)]]), \
                 patch.object(bp, "auth_ready", return_value=False), patch.object(bp, "_port_state", return_value="free"), \
                 patch.object(bp, "_identity", return_value=identity), \
                 patch.object(bp, "probe", return_value=("ok", "head")), \
                 patch.object(bp.startup, "inspect", return_value=dict(checkout="ok", branch="main", dirty=False)):
                report = dashboard.collect(bp, roots)
            self.assertEqual(report["resources"][0]["access"], "Owned here")
            self.assertTrue(report["leases"][0]["verified"])

    def evidence(self, snapshots, records):
        """Collect from isolated lease files and simulated read-only probes."""
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
            root = Path(tmp)
            server = root / "server"
            server.mkdir()
            hubs = []
            for index, components in enumerate(records):
                hub = root / f"hub{index}"
                hub.mkdir()
                runs = hub / "bp-runs"
                runs.mkdir()
                hubs.append((hub, hub))
                for component, record in components.items():
                    (runs / f"{component}.json").write_text(json.dumps(record))
            identity = dict(root=str(server.resolve()), revision="rev", device=1, inode=2,
                            containers=["pg", "api"], compose_project="beerpassport-local")
            for _, hub in hubs:
                path = hub / "bp-runs" / "shared.json"
                if path.exists():
                    data = json.loads(path.read_text())
                    data["identity"] = {**identity, **data.get("identity", {})}
                    path.write_text(json.dumps(data))
            roots = dict(hub=hubs[0][1], server=server, mobile=root / "mobile", admin=root / "admin")
            stack.enter_context(patch.object(dashboard, "_hub_dirs", side_effect=lambda _: iter(hubs)))
            stack.enter_context(patch.object(bp, "GIT_DIR", hubs[0][0]))
            stack.enter_context(patch.object(bp, "IOS_OWNERS", root / "missing"))
            for method, value in (("_paired_ios_status", []), ("_status_server_valid", True),
                                  ("_identity", identity), ("auth_ready", True), ("_port_state", "free"),
                                  ("_api_healthy", True), ("frank_checkout", root / "frank")):
                stack.enter_context(patch.object(bp, method, return_value=value))
            stack.enter_context(patch.object(bp, "_compose_snapshot", side_effect=snapshots))
            stack.enter_context(patch.object(dashboard, "_manager_matches",
                                             side_effect=lambda directory, component, record, module: record.get("valid", False)))
            stack.enter_context(patch.object(bp.startup, "inspect", return_value=dict(checkout="ok", branch="main", dirty=False)))
            return dashboard.collect(bp, roots)

    @staticmethod
    def shared(running=True):
        return [dict(id="pg", service="postgres", running=running, health="healthy", config_identity="current"),
                dict(id="api", service="api", running=running, health="none", config_identity="current")]

    def test_stopped_matching_lease_is_recorded_and_shutdown_remains_conditional(self):
        report = self.evidence([self.shared(False), []], [{"shared": {"created": True}}])
        resource = report["resources"][0]
        lease = report["leases"][0]
        self.assertEqual((resource["state"], resource["owner"], resource["access"]),
                         ("Stopped", "This hub (recorded)", "Recorded here"))
        self.assertTrue(lease["container_match"])
        self.assertFalse(lease["verified"])
        self.assertTrue(lease["shutdown_candidate"])
        self.assertEqual(dashboard._shared_commands(report)[1], "Conditional")
        self.assertIn("Containers match / stopped", dashboard.render(report, section="owners"))

    def test_multiple_auth_and_admin_controllers_are_conflicts(self):
        records = [{"auth": {"valid": True}, "admin": {"valid": True}} for _ in range(2)]
        report = self.evidence([[], []], records)
        resources = {r["name"]: r for r in report["resources"]}
        for name in ("Auth Emulator", "Admin"):
            self.assertEqual((resources[name]["state"], resources[name]["owner"], resources[name]["access"]),
                             ("Conflict", "Conflict", "Preserve"))
        self.assertIn("./bp up auth", dashboard.render(report))
        self.assertIn("Blocked", dashboard.render(report))
        self.assertEqual(dashboard._session_launch(report), "Blocked")

    def test_partial_docker_or_ambiguous_lease_cannot_grant_ownership(self):
        for snapshots, records in (([self.shared(), None], [{"shared": {"created": True}}]),
                                   ([self.shared(), []], [{"shared": {"created": True}},
                                                          {"shared": {"created": True, "identity": {"containers": []}}}])):
            with self.subTest(snapshots=snapshots, records=records):
                report = self.evidence(snapshots, records)
                self.assertEqual(report["resources"][0]["access"], "Preserve")
                self.assertFalse(any(l["verified"] or l["shutdown_candidate"] for l in report["leases"]))
                self.assertEqual(dashboard._shared_commands(report), ("Unknown", "Unknown"))
                self.assertIn("./bp franksim          Check at launch", dashboard.frank_render(report))

    def test_verified_local_and_compatible_peer_ownership(self):
        local = self.evidence([self.shared(), []], [{"shared": {"created": True}}])
        self.assertEqual(local["resources"][0]["access"], "Owned here")
        self.assertEqual(dashboard._shared_commands(local)[1], "Conditional")
        peer = self.evidence([self.shared(), []], [{}, {"shared": {"created": True}}])
        self.assertEqual(peer["resources"][0]["access"], "Borrowable")
        self.assertEqual(dashboard._shared_commands(peer)[1], "Blocked")

    def test_unverified_controller_beside_verified_controller_is_preserved(self):
        report = self.evidence([[], []], [{"auth": {"valid": True}}, {"auth": {"valid": False}}])
        auth = next(r for r in report["resources"] if r["name"] == "Auth Emulator")
        self.assertEqual((auth["state"], auth["access"]), ("Unknown", "Preserve"))
        self.assertEqual(dashboard._session_launch(report), "Unknown")

    def test_healthy_auth_with_exited_controller_is_reusable(self):
        report = self.evidence([[], []], [{"auth": {"manager_pid": 99999999, "valid": False}}])
        auth = next(r for r in report["resources"] if r["name"] == "Auth Emulator")
        self.assertEqual((auth["state"], auth["owner"], auth["access"]), ("Responding", "Stale record", "Reuse candidate"))

    def test_legacy_config_never_grants_shutdown_or_live_ownership(self):
        snapshot = self.shared()
        snapshot[0]["config_identity"] = "recognized-legacy-postgres"
        report = self.evidence([snapshot, []], [{"shared": {"created": True}}])
        self.assertFalse(report["leases"][0]["verified"])
        self.assertFalse(report["leases"][0]["shutdown_candidate"])
        self.assertEqual(dashboard._shared_commands(report)[1], "Blocked")

    def test_stopped_lease_with_changed_revision_cannot_shutdown(self):
        report = self.evidence([self.shared(False), []],
                               [{"shared": {"created": True, "identity": {"revision": "old"}}}])
        self.assertTrue(report["leases"][0]["container_match"])
        self.assertFalse(report["leases"][0]["shutdown_candidate"])
        self.assertEqual(dashboard._shared_commands(report)[1], "Blocked")

    def test_help_and_status_dispatch(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(bp.main(["franksim", "--help"]), 0)
        self.assertIn("Choose a device", output.getvalue())
        self.assertIn("18pm", output.getvalue())
        with patch.object(dashboard, "collect", return_value={"branches": [{"name": "hub", "checkout": "ok"}]}), \
             patch.object(dashboard, "render", return_value="dashboard") as render, \
             contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(bp.main(["status", "--owners"]), 0)
            self.assertEqual(output.getvalue().strip(), "dashboard")
            self.assertEqual(render.call_args.args[2], "owners")


if __name__ == "__main__":
    unittest.main()
