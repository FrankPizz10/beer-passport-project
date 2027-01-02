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

    def test_live_controller_blocks_recovery(self):
        bp = SimpleNamespace(_read_lease=lambda _: dict(manager_pid=123))
        from contextlib import nullcontext
        with patch.object(orphan, "owner_context", return_value=nullcontext()), patch.object(orphan.os, "kill") as kill:
            with self.assertRaisesRegex(ValueError, "Controller PID still exists"):
                orphan.plan(bp, {}, "/hub")
            kill.assert_called_once_with(123, 0)


if __name__ == "__main__":
    unittest.main()
