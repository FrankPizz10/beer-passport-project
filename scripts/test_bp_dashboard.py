"""Dashboard evidence, formatting and dispatch tests without live services."""
import contextlib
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
        self.assertIn("\033[32mRunning\033[0m", colored)
        import re
        self.assertEqual(re.sub(r"\x1b\[[0-9;]*m", "", colored), plain)

    def test_controller_requires_held_guard_and_matching_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            locks = root / "bp-locks"
            locks.mkdir()
            lock = locks / "mobile.service.lock"
            lease = dict(created=True, run_id="run", manager_pid=123)
            lock.write_text(json.dumps(dict(run_id="run", manager_pid=123)))
            with patch.object(bp, "_pid_exists", return_value=True):
                self.assertFalse(dashboard._manager_matches(root, "mobile", lease, bp))
                with lock.open("r+") as stream:
                    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.assertTrue(dashboard._manager_matches(root, "mobile", lease, bp))
                    self.assertFalse(dashboard._manager_matches(root, "mobile", dict(lease, run_id="other"), bp))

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
            self.assertEqual(report["resources"][0]["access"], "—")
            text = dashboard.render(report)
            self.assertIn("Issues", text)
            self.assertIn("Docker inspection", text)
            self.assertIn("Blocked", text)
            self.assertIn("no inherent owner", text)

    def test_shared_peer_lease_requires_exact_container_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runs = root / "bp-runs"
            runs.mkdir()
            identity = dict(root=str(root.resolve()), containers=["pg", "api"], compose_project="beerpassport-local")
            (runs / "shared.json").write_text(json.dumps(dict(created=True, identity=identity)))
            roots = dict.fromkeys(("hub", "mobile", "server", "admin"), root)
            snapshot = [dict(id="pg", service="postgres", running=True, health="healthy"),
                        dict(id="api", service="api", running=True, health="none")]
            with patch.object(dashboard, "_hub_dirs", side_effect=lambda _: iter([(root, root)])), \
                 patch.object(bp, "GIT_DIR", root), patch.object(bp, "IOS_OWNERS", root / "missing"), \
                 patch.object(bp, "_paired_ios_status", return_value=[]), \
                 patch.object(bp, "_status_server_valid", return_value=True), \
                 patch.object(bp, "_compose_snapshot", side_effect=[snapshot, [
                     dict(id="old-pg", service="postgres", running=False),
                     dict(id="old-api", service="api", running=False)]]), \
                 patch.object(bp, "auth_ready", return_value=False), patch.object(bp, "_port_state", return_value="free"), \
                 patch.object(bp, "probe", return_value=("ok", "head")), \
                 patch.object(bp.startup, "inspect", return_value=dict(checkout="ok", branch="main", dirty=False)):
                report = dashboard.collect(bp, roots)
            self.assertEqual(report["resources"][0]["access"], "Owned here")
            self.assertTrue(report["leases"][0]["verified"])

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
