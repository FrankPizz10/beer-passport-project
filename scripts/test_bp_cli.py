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

    def test_origin_validator_accepts_https_and_ssh_formats(self):
        expected = "FrankPizz10/beer-passport"
        for origin in (
            "https://github.com/FrankPizz10/beer-passport.git",
            "https://github.com:443/FrankPizz10/beer-passport.git",
            "git@github.com:FrankPizz10/beer-passport.git",
            "ssh://git@github.com/FrankPizz10/beer-passport.git",
        ):
            with self.subTest(origin=origin):
                self.assertTrue(bp_cli.is_expected_origin(origin, expected))

    def test_origin_validator_rejects_other_repositories_and_hosts(self):
        expected = "FrankPizz10/beer-passport"
        for origin in (
            "https://github.com/other/beer-passport.git",
            "https://example.com/FrankPizz10/beer-passport.git",
            "git@github.com:FrankPizz10/beer-passport-admin.git",
        ):
            with self.subTest(origin=origin):
                self.assertFalse(bp_cli.is_expected_origin(origin, expected))

    def test_valid_worktree_path_runs_command_after_origin_verification(self):
        calls = []
        with patch.object(bp_cli, "probe", return_value=("ok", "git@github.com:FrankPizz10/beer-passport.git")) as probe, \
                patch.object(bp_cli, "execute", side_effect=lambda argv, cwd: calls.append((argv, cwd)) or 0):
            result = bp_cli.run_repo(self.roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 0)
        probe.assert_called_once()
        self.assertEqual(calls, [(["npm", "test"], self.roots["mobile"])])

    def test_wrong_repository_override_is_rejected_before_command(self):
        with patch.object(bp_cli, "probe", return_value=("ok", "https://github.com/FrankPizz10/beer-passport-admin.git")), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as output:
            result = bp_cli.run_repo(self.roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("wrong repository", output.getvalue())
        execute.assert_not_called()

    def test_missing_git_metadata_is_rejected_before_command(self):
        with patch.object(bp_cli, "probe", return_value=("unknown", "")), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as output:
            result = bp_cli.run_repo(self.roots, "server", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("local Git origin is unavailable", output.getvalue())
        self.assertIn("BP_SERVER_ROOT", output.getvalue())
        execute.assert_not_called()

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
