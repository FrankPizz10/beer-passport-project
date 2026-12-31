import contextlib
import io
import json
import os
import unittest
from unittest.mock import patch

import bp_cli as bp
import bp_presentation as presentation
import bp_dashboard as dashboard


class PresentationTests(unittest.TestCase):
    def test_default_status_is_readable_in_a_pipe(self):
        report = {"branches": [{"name": "hub", "checkout": "ok"}]}
        with patch.object(dashboard, "collect", return_value=report), \
             patch.object(dashboard, "render", return_value="BeerPassport workspace") as render, \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["status"]), 0)
        self.assertEqual(out.getvalue().strip(), "BeerPassport workspace")
        self.assertFalse(render.call_args.args[1])

    def test_explicit_json_stays_machine_readable(self):
        report = {"schema_version": 1, "checkout": {"checkout": "ok"}}
        with patch.object(bp, "_status_report", return_value=report), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["status", "--json"]), 0)
        self.assertEqual(json.loads(out.getvalue()), report)

    def test_report_preserves_commands_and_uses_terminal_foreground(self):
        text = "Guided local recovery\n1. Preserve data\n  Hold auth · evidence missing\n  ./bp fix reset --plan"
        plain = presentation.report_text(text, False, 60)
        colored = presentation.report_text(text, True, 60)
        self.assertNotIn("\033", plain)
        self.assertIn("\033[1m", colored)
        self.assertNotIn("\033[30m", colored)
        self.assertIn("./bp fix reset --plan", plain)
        with patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(presentation.color_enabled(io.StringIO()))
        self.assertEqual(dashboard.paint("detail", "muted", True), "detail")

    def test_service_json_is_explicit(self):
        with patch.object(bp, "_port_state", return_value="free"), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["services", "--json"]), 0)
        self.assertEqual(len(json.loads(out.getvalue())["checks"]), 4)

    def test_fix_json_is_read_only_and_has_no_ansi(self):
        report = {"resources": [{"name": "API", "state": "Running", "owner": "unknown", "access": "Preserve"}],
                  "issues": [("warn", "Ownership unverified")]}
        with patch.object(dashboard, "collect", return_value=report), \
             patch.object(bp.bp_fix, "summary", return_value="Local diagnostics"), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(bp.main(["fix", "--json"]), 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["resources"][0]["name"], "API")
        self.assertNotIn("\033", out.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp.main(["fix", "reset", "--json"]), 2)


if __name__ == "__main__":
    unittest.main()
