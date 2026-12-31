"""Terminal presentation shared by read-only reports and recovery prompts."""
import os
import re
import shutil
import sys
import textwrap


def color_enabled(stream=None):
    stream = stream or sys.stdout
    return stream.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"


def report_text(text, color=False, width=100):
    """Keep commands and paths intact while making recovery steps easy to scan."""
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        heading = (bool(re.match(r"^\d+\. ", stripped)) or
                   stripped.startswith(("Guided local recovery", "Local diagnostics", "Inspect ",
                                        "Repair plan", "Shared service evidence", "Inspect next")))
        alert = stripped.startswith(("Hold ", "Hold:", "Paused ", "Launch paused:", "× ", "! ", "Archive held:"))
        if heading and lines and lines[-1]:
            lines.append("")
        # Keep shell commands, identifiers and file paths copyable.
        if (len(line) > width and "./bp" not in line and "/" not in line and
                not line.lstrip().startswith(("Type ", "Apply:"))):
            indent = len(line) - len(line.lstrip())
            parts = textwrap.wrap(line, width=max(40, width), subsequent_indent=" " * (indent + 2),
                                  break_long_words=False, break_on_hyphens=False)
        else:
            parts = [line]
        for part in parts:
            if color and (heading or alert):
                # Bold uses the terminal's own foreground, readable in light and dark themes.
                part = "\033[1m" + part + "\033[0m"
            lines.append(part)
    return "\n".join(lines)


def print_report(text):
    width = min(100, shutil.get_terminal_size((100, 24)).columns)
    print(report_text(text, color_enabled(), width))


def doctor_text(report):
    if "project" in report:
        name = report["project"]
        lines = [f"{name}: {report.get('checkout', 'unknown')}",
                 "  " + str(report.get("root", "unknown"))]
        if report.get("branch"):
            lines.append(f"  {report['branch']} · {str(report.get('head', 'unknown'))[:8]} · "
                         + ("modified" if report.get("dirty") else "clean"))
        if report.get("next"):
            lines.append("  Next: " + report["next"])
        return "\n".join(lines)
    lines = ["Mobile doctor", "  Checkout: " + str(report.get("checkout", "unknown"))]
    for check in report.get("checks", []):
        lines.append(f"  {check.get('name', 'check')}: {check.get('status', 'unknown')} · "
                     + str(check.get("detail", "")))
        if check.get("action"):
            lines.append("    Next: " + str(check["action"]))
    return "\n".join(lines)
