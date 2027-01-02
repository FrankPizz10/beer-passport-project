import unittest
from types import SimpleNamespace
from unittest.mock import patch
import bp_orphan as orphan


class OrphanTests(unittest.TestCase):
    def test_changed_plan_never_signals(self):
        with patch.object(orphan, "plan", return_value={"id": "new"}), patch.object(orphan.os, "killpg") as kill:
            with self.assertRaisesRegex(ValueError, "Plan changed"):
                orphan.apply(None, None, "/hub", "old")
            kill.assert_not_called()

    def test_approved_stop_waits_for_isolated_launcher(self):
        import os
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
        self.addCleanup(lambda: child.poll() is None and child.kill())
        with tempfile.TemporaryDirectory() as directory:
            bp = SimpleNamespace(IOS_OWNERS=Path(directory))
            proposal = dict(id="fixture", child=dict(pid=child.pid, pgid=child.pid), device="fixture")
            def absent(_):
                return child.poll() is not None
            with patch.object(orphan, "plan", return_value=proposal), \
                 patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
                 patch("builtins.input", return_value="STOP fixture"), \
                 patch.object(orphan, "module", return_value=SimpleNamespace(
                     group_absent=absent, device_shutdown=lambda _: True)):
                self.assertEqual(orphan.apply(bp, {}, "/fixture", "fixture"), 0)
            self.assertIsNotNone(child.wait(timeout=5))

    def test_missing_owner_never_shuts_down_unverified_device(self):
        import tempfile
        from pathlib import Path
        proposal = dict(id="fixture", child=dict(pid=123, pgid=123), device="fixture")
        resources = SimpleNamespace(group_absent=lambda _: True, device_shutdown=lambda _: False)
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(orphan, "plan", return_value=proposal), \
             patch.object(orphan.os, "killpg"), patch.object(orphan, "module", return_value=resources), \
             patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
             patch("builtins.input", return_value="STOP fixture"), patch.object(orphan.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "ownership disappeared"):
                orphan.apply(SimpleNamespace(IOS_OWNERS=Path(directory)), {}, "/fixture", "fixture")
            run.assert_not_called()

    def test_live_controller_blocks_recovery(self):
        bp = SimpleNamespace(_read_lease=lambda _: dict(manager_pid=123))
        from contextlib import nullcontext
        with patch.object(orphan, "owner_context", return_value=nullcontext()), patch.object(orphan.os, "kill") as kill:
            with self.assertRaisesRegex(ValueError, "Controller PID still exists"):
                orphan.plan(bp, {}, "/hub")
            kill.assert_called_once_with(123, 0)


if __name__ == "__main__":
    unittest.main()
