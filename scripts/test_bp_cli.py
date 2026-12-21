"""Focused tests for the bp command adapter."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bp_cli


class BpCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.roots = {name: Path(self.temp.name) / name for name in bp_cli.DEFAULTS}
        for path in self.roots.values():
            path.mkdir()

    def invoke(self, args, code=0):
        calls = []

        def run(command, cwd):
            calls.append((command, cwd))
            return code

        with patch.object(bp_cli, "run_repo", side_effect=lambda _roots, repo, cmd: run(cmd, self.roots[repo])):
            result = bp_cli.main(args)
        return result, calls

    def test_doctor_mobile_reuses_existing_doctor_json(self):
        result, calls = self.invoke(["doctor", "mobile"])
        self.assertEqual(result, 0)
        self.assertEqual(calls[0][0], ["npm", "run", "--silent", "ios:doctor", "--", "--json"])

    def test_verify_resume_is_forwarded_to_existing_verifier(self):
        result, calls = self.invoke(["verify", "mobile", "--resume"])
        self.assertEqual(result, 0)
        self.assertEqual(calls[0][0], ["npm", "run", "--silent", "ios:verify", "--", "--resume"])

    def test_verify_rejects_unsupported_flags(self):
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            result = bp_cli.main(["verify", "mobile", "--force"])
        self.assertEqual(result, 2)
        self.assertIn("Usage:", output.getvalue())

    def test_check_stops_and_propagates_first_failure(self):
        result, calls = self.invoke(["check", "server"], code=17)
        self.assertEqual(result, 17)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], ["npm", "run", "lint"])

    def test_missing_checkout_is_clear_and_nonzero(self):
        roots = dict(self.roots, mobile=Path(self.temp.name) / "missing")
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            result = bp_cli.run_repo(roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("mobile checkout not found", output.getvalue())
        self.assertIn("BP_MOBILE_ROOT", output.getvalue())

    def test_unavailable_underlying_command_is_clear_and_127(self):
        with patch.object(bp_cli.subprocess, "run", side_effect=FileNotFoundError):
            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                result = bp_cli.execute(["not-installed"], self.roots["hub"])
        self.assertEqual(result, 127)
        self.assertIn("required command unavailable: not-installed", output.getvalue())

    def test_context_a4_points_to_approved_brief(self):
        with tempfile.TemporaryDirectory() as directory:
            hub = Path(directory)
            (hub / "issues").mkdir()
            (hub / "issues/015-api-contracts.md").touch()
            roots = dict(self.roots, hub=hub)
            with patch.object(bp_cli, "roots_from_env", return_value=roots), contextlib.redirect_stdout(io.StringIO()) as output:
                result = bp_cli.main(["context", "A4"])
        self.assertEqual(result, 0)
        self.assertIn("015-api-contracts.md", output.getvalue())


if __name__ == "__main__":
    unittest.main()
