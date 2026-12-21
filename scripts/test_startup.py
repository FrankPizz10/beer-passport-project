import subprocess
import unittest
from unittest.mock import patch

import startup


class StartupTests(unittest.TestCase):
    def check(self, remote, prs=("ok", ""), local=False):
        responses = [
            ("ok", str(startup.HUB)),
            ("ok", "git@github.com:FrankPizz10/beer-passport.git"),
            ("ok", "a" * 40), ("ok", "release/2.0"), ("ok", " M file"),
            ("ok", "codex/a3"), remote, prs, ("ok", "94"),
        ]
        with patch.object(startup, "probe", side_effect=responses) as run:
            data = startup.inspect("mobile", startup.HUB, local, "codex/a3")
            if local:
                self.assertEqual(run.call_count, 6)
            self.assertTrue(data["featureExistsLocally"])
            self.assertTrue(data["dirty"])
            return data

    def test_local_only(self):
        self.assertEqual(self.check(None, local=True)["remote"], "unchecked")

    def test_refs(self):
        for digit, state in (("a", "matches"), ("b", "differs")):
            data = self.check(("ok", digit * 40 + "\trefs/heads/release/2.0"))
            self.assertEqual(data["remote"], state)
            self.assertEqual(data["merged"], [94])
        self.assertEqual(self.check(("ok", ""))["remote"], "missing_ref")

    def test_partial_evidence(self):
        data = self.check(("dns", ""), ("missing_tool", ""))
        self.assertEqual((data["remote"], data["prs"]), ("dns", "missing_tool"))
        self.assertNotIn("open", data)
        self.assertIn("Continue independent work", data["next"])
        self.assertEqual(self.check(("dns", ""))["merged"], [94])

    def test_git_denial(self):
        with patch.object(startup, "probe", return_value=("denied", "")):
            data = startup.inspect("mobile", startup.HUB, False, None)
            self.assertEqual(data["checkout"], "denied")
            self.assertNotIn("remoteHead", data)

    def test_redaction(self):
        for msg, expected in (("Could not resolve host", "dns"),
                              ("Operation not permitted", "denied"),
                              ("unexpected", "unknown")):
            result = subprocess.CompletedProcess([], 1, "private", msg + " private")
            with patch("subprocess.run", return_value=result):
                self.assertEqual(startup.probe(".", "git"), (expected, ""))


if __name__ == "__main__":
    unittest.main()
