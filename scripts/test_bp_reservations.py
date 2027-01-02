import json
import os
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import bp_reservations as reservations


class ReservationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        owners = root / "owners"
        owners.mkdir(mode=0o700)
        self.name = "shared-borrow-" + "a" * 32 + ".json"
        self.path = owners / self.name
        self.path.write_text(json.dumps(dict(pid=987654321, purpose="franksim")))
        self.path.chmod(0o600)
        metadata = root / "git"
        archive = metadata / "bp-archives" / "franksim-test"
        archive.mkdir(parents=True, mode=0o700)
        self.session = archive / "record.json"
        self.record = dict(manager_pid=987654321, started=int(time.time()),
                           socket=str(root / "missing"),
                           identity=dict(simulator_udid="device", shared_reservation=self.name),
                           resource_evidence=dict(child=dict(pid=1, pgid=1, started="test"), ports=[8081]))
        # The reservation precedes the session's recorded start.
        os.utime(self.path, (self.record["started"] - 1,) * 2)
        self.session.write_text(json.dumps(self.record))
        self.bp = SimpleNamespace(IOS_OWNERS=owners)
        self.metadata = metadata
        for name, kwargs in (
            ("_metadata_dirs", dict(return_value=[metadata])),
            ("group_absent", dict(return_value=True)),
            ("device_shutdown", dict(return_value=True)),
            ("_listener_absent", dict(return_value=True)),
            ("ipv6_listener_absent", dict(return_value=True)),
            ("os.kill", dict(side_effect=ProcessLookupError)),
        ):
            p = patch("bp_reservations." + name, **kwargs)
            p.start()
            self.addCleanup(p.stop)

    def test_plan_preserves_record(self):
        plan = reservations.plan(self.bp, self.name)
        self.assertTrue(plan["id"])
        self.assertTrue(self.path.exists())

    def test_live_child_and_mismatched_session_block(self):
        with patch.object(reservations, "group_absent", return_value=False):
            with self.assertRaises(ValueError):
                reservations.plan(self.bp, self.name)
        self.record["identity"]["shared_reservation"] = "another"
        self.session.write_text(json.dumps(self.record))
        with self.assertRaises(ValueError):
            reservations.plan(self.bp, self.name)


if __name__ == "__main__":
    unittest.main()
