import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import bp_shared_restart as restart


class RestartTests(unittest.TestCase):
    def test_rejects_unverified_continuity(self):
        bp = SimpleNamespace(_identity=lambda *a: {})
        lease = dict(component="shared", record=dict(identity={}), hub="/hub")
        with patch.object(restart, "module") as module:
            module.side_effect = lambda name: (SimpleNamespace(collect=lambda *a: dict(leases=[lease]))
                if name == "bp_dashboard" else SimpleNamespace(checkout_continuity=lambda *a: False))
            with self.assertRaisesRegex(ValueError, "continuity"):
                restart.plan(bp, dict(server=Path("/fixture")))

    def test_changed_plan_never_starts_containers(self):
        with patch.object(restart, "plan", return_value=dict(id="new")), patch.object(restart.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "Changed plan"):
                restart.apply(None, None, "old")
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
