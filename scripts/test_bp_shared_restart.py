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

    def test_retry_after_database_started(self):
        from contextlib import nullcontext
        rows = [dict(id="pg", service="postgres", running=True, health="healthy"),
                dict(id="api", service="api", running=False, health="none")]
        record = dict(identity=dict(compose_project="local", port=54329, api_port=3000))
        bp = SimpleNamespace(_identity=lambda *a: {}, _shared_runtime=lambda *a:
            dict(project="local", postgres_port=54329, api_port=3000),
            _owned_compose_snapshot=lambda *a: rows, _port_state=lambda p: "busy" if p == 54329 else "free",
            _read_lease=lambda *a: record)
        with patch.object(restart, "module") as module, patch.object(restart, "owner_context", return_value=nullcontext()):
            module.side_effect = lambda name: (SimpleNamespace(collect=lambda *a: dict(leases=[
                dict(component="shared", record=record, hub="/hub")])) if name == "bp_dashboard"
                else SimpleNamespace(checkout_continuity=lambda *a: True))
            plan = restart.plan(bp, dict(server=Path("/fixture")))
            self.assertEqual(plan["rows"], rows)

    def test_apply_retries_only_stopped_api(self):
        from contextlib import nullcontext
        rows = [dict(id="pg", service="postgres", running=True, health="healthy"),
                dict(id="api", service="api", running=False, health="none")]
        record = dict(identity={})
        proposal = dict(id="retry", hub="/hub", record=record, rows=rows)
        bp = SimpleNamespace(_read_lease=lambda *a: record, _identity=lambda *a: {},
            _owned_compose_snapshot=lambda *a: rows, _port_state=lambda p: "free",
            _shared_runtime=lambda *a: dict(postgres_port=54329, api_port=3000,
                                           compose="local", project="local"),
            _wait_compose_ready=lambda *a, **k: rows, _compose_healthy=lambda *a: True,
            _api_healthy=lambda *a: True, _paired_ios_guard=lambda **k: nullcontext(),
            _component_lock=lambda *a: nullcontext())
        record["identity"]["compose_project"] = "local"
        def start(args, **kwargs):
            self.assertEqual(args, ["docker", "start", "api"])
            rows[1]["running"] = True
        with patch.object(restart, "plan", return_value=proposal), \
             patch.object(restart, "owner_context", return_value=nullcontext()), \
             patch.object(restart, "module", return_value=SimpleNamespace(checkout_continuity=lambda *a: True)), \
             patch.object(restart.subprocess, "run", side_effect=start) as run, \
             patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
             patch("builtins.input", return_value="RESTART retry"):
            restart.apply(bp, dict(server=Path("/fixture")), "retry")
            run.assert_called_once()

    def test_changed_plan_never_starts_containers(self):
        with patch.object(restart, "plan", return_value=dict(id="new")), patch.object(restart.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "Changed plan"):
                restart.apply(None, None, "old")
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
