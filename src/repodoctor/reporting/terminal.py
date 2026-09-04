"""Terminal reporter with clean styling, ANSI color detection, and accessibility-first formatting."""

from __future__ import annotations

import os
import sys
from typing import TextIO

from repodoctor import __version__
from repodoctor.models import Category, Finding, PassedCheck, ScanResult, Severity
from repodoctor.reporting.base import BaseReporter


class TerminalReporter(BaseReporter):
    """Formats scan results into human-friendly terminal output."""

    def __init__(
        self,
        color: bool | None = None,
        verbose: bool = False,
        stream: TextIO | None = None,
    ) -> None:
        self.stream = stream or sys.stdout
        self.verbose = verbose

        # Determine whether color output should be enabled
        if color is not None:
            self.color = color
        else:
            self.color = self._detect_color_support()

    def _detect_color_support(self) -> bool:
        """Check if terminal supports ANSI color and NO_COLOR is not requested."""
        if "NO_COLOR" in os.environ:
            return False
        if os.environ.get("TERM") == "dumb":
            return False
        if hasattr(self.stream, "isatty") and not self.stream.isatty():
            return False
        return True

    def _style(self, text: str, *codes: str) -> str:
        """Apply ANSI style codes if color is enabled."""
        if not self.color or not codes:
            return text
        code_seq = ";".join(codes)
        return f"\033[{code_seq}m{text}\033[0m"

    def _bold(self, text: str) -> str:
        return self._style(text, "1")

    def _dim(self, text: str) -> str:
        return self._style(text, "2")

    def _green(self, text: str) -> str:
        return self._style(text, "32")

    def _yellow(self, text: str) -> str:
        return self._style(text, "33")

    def _red(self, text: str) -> str:
        return self._style(text, "31")

    def _magenta(self, text: str) -> str:
        return self._style(text, "35")

    def _cyan(self, text: str) -> str:
        return self._style(text, "36")

    def _score_color(self, score: int) -> str:
        """Format score with semantic coloring."""
        if score >= 80:
            return self._green(str(score))
        if score >= 60:
            return self._yellow(str(score))
        return self._red(str(score))

    def _severity_badge(self, severity: Severity) -> str:
        """Accessible text badge with styling."""
        badges = {
            Severity.CRITICAL: self._style("[CRITICAL]", "1", "31"),
            Severity.HIGH: self._style("[HIGH]", "1", "31"),
            Severity.MEDIUM: self._style("[MEDIUM]", "1", "33"),
            Severity.LOW: self._style("[LOW]", "33"),
            Severity.INFO: self._style("[INFO]", "36"),
        }
        return badges[severity]

    def _render_meter(self, score: int, width: int = 12) -> str:
        """Render an ASCII/Unicode progress bar representing a score."""
        filled_len = round((score / 100) * width)
        filled = "#" * filled_len
        empty = "-" * (width - filled_len)
        bar = f"[{filled}{empty}]"
        if score >= 80:
            return self._green(bar)
        if score >= 60:
            return self._yellow(bar)
        return self._red(bar)

    def render(self, result: ScanResult) -> str:
        lines: list[str] = []

        # Banner Header
        lines.append("")
        lines.append(f"{self._bold('RepoDoctor')} {self._dim(f'v{__version__}')} - Repository Health Analyzer")
        lines.append(self._dim("=" * 54))

        # Overall Score Card
        score_str = self._score_color(result.overall_score)
        meter = self._render_meter(result.overall_score, width=15)
        lines.append(f" Overall Health Score:  {self._bold(score_str)} / 100  {meter}")
        lines.append(self._dim("-" * 54))

        # Category Breakdown
        lines.append(self._bold(" Category Health Breakdown:"))
        for category, cat_score in result.category_scores.items():
            cat_name = category.display_name.ljust(22)
            cat_meter = self._render_meter(cat_score, width=10)
            score_formatted = str(cat_score).rjust(3)
            colored_score = self._score_color(cat_score)
            lines.append(f"   {cat_name} {colored_score}/100  {cat_meter}")

        lines.append(self._dim("-" * 54))

        # Summary Metrics
        crit_count = len(result.findings_by_severity(Severity.CRITICAL))
        high_count = len(result.findings_by_severity(Severity.HIGH))
        med_count = len(result.findings_by_severity(Severity.MEDIUM))
        low_count = len(result.findings_by_severity(Severity.LOW))
        info_count = len(result.findings_by_severity(Severity.INFO))

        metrics = [
            f"{self._green(str(result.passed_count))} passed",
            f"{self._red(str(crit_count))} critical" if crit_count else "0 critical",
            f"{self._red(str(high_count))} high" if high_count else "0 high",
            f"{self._yellow(str(med_count))} medium" if med_count else "0 medium",
            f"{self._dim(str(low_count + info_count))} low/info",
        ]
        lines.append(f" Summary: {', '.join(metrics)}")
        lines.append(self._dim("=" * 54))

        # Findings Detail
        if result.findings:
            lines.append("")
            lines.append(self._bold(f"Findings ({len(result.findings)} issue{'s' if len(result.findings) != 1 else ''} to address):"))
            lines.append("")

            # Sort findings by severity rank descending
            sorted_findings = sorted(result.findings, key=lambda f: f.severity.rank, reverse=True)

            for finding in sorted_findings:
                badge = self._severity_badge(finding.severity)
                rule_tag = self._dim(f"[{finding.rule_id}]")
                lines.append(f"{badge} {rule_tag} {self._bold(finding.title)}")
                if finding.file_path:
                    lines.append(f"  Target: {self._cyan(finding.file_path)}")
                lines.append(f"  Issue:  {finding.message}")
                lines.append(f"  {self._dim('Why it matters:')} {finding.explanation}")
                lines.append(f"  {self._green('Action:')}         {finding.recommendation}")
                lines.append("")
        else:
            lines.append("")
            lines.append(self._green(" No issues discovered! Repository structure is exceptionally healthy."))
            lines.append("")

        # Passed Checks Section
        if self.verbose:
            lines.append(self._bold(f"Passed Checks ({result.passed_count}):"))
            for passed in result.passed_checks:
                tag = self._green("[PASS]")
                rule_tag = self._dim(f"[{passed.rule_id}]")
                lines.append(f"  {tag} {rule_tag} {passed.title}: {passed.message}")
            lines.append("")
        elif result.passed_count > 0:
            lines.append(self._dim(f"({result.passed_count} check(s) passed. Run with --verbose to display details.)"))
            lines.append("")

        return "\n".join(lines)
