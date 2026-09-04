"""Markdown reporter formatted for GitHub pull requests, issues, and CI summaries."""

from __future__ import annotations

from repodoctor.models import Category, Finding, PassedCheck, ScanResult, Severity
from repodoctor.reporting.base import BaseReporter


class MarkdownReporter(BaseReporter):
    """Formats scan results into GitHub-flavored Markdown."""

    def render(self, result: ScanResult) -> str:
        lines: list[str] = []

        lines.append("# RepoDoctor Repository Health Report")
        lines.append("")
        lines.append(f"**Target Directory:** `{result.target_path}`  ")
        lines.append(f"**Overall Health Score:** **`{result.overall_score}/100`**  ")
        if "duration_seconds" in result.metadata:
            lines.append(f"**Scan Duration:** {result.metadata['duration_seconds']}s  ")
        lines.append("")

        # Category Table
        lines.append("## Category Health Breakdown")
        lines.append("")
        lines.append("| Category | Score | Status |")
        lines.append("| :--- | :---: | :--- |")
        for cat, score in result.category_scores.items():
            status = "Healthy" if score >= 80 else ("Needs Attention" if score >= 60 else "Critical")
            lines.append(f"| {cat.display_name} | `{score}/100` | {status} |")
        lines.append("")

        # Summary Breakdown
        crit = len(result.findings_by_severity(Severity.CRITICAL))
        high = len(result.findings_by_severity(Severity.HIGH))
        med = len(result.findings_by_severity(Severity.MEDIUM))
        low = len(result.findings_by_severity(Severity.LOW))
        info = len(result.findings_by_severity(Severity.INFO))

        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Passed Checks:** {result.passed_count}")
        lines.append(f"- **Total Findings:** {len(result.findings)}")
        lines.append(f"  - Critical: {crit}")
        lines.append(f"  - High: {high}")
        lines.append(f"  - Medium: {med}")
        lines.append(f"  - Low: {low}")
        lines.append(f"  - Info: {info}")
        lines.append("")

        # Findings
        if result.findings:
            lines.append("## Findings & Recommendations")
            lines.append("")

            sorted_findings = sorted(result.findings, key=lambda f: f.severity.rank, reverse=True)
            for finding in sorted_findings:
                lines.append(f"### [{finding.severity.value}] `[{finding.rule_id}]` {finding.title}")
                lines.append("")
                if finding.file_path:
                    lines.append(f"- **File:** `{finding.file_path}`")
                lines.append(f"- **Category:** {finding.category.display_name}")
                lines.append(f"- **Problem:** {finding.message}")
                lines.append(f"- **Why it matters:** {finding.explanation}")
                lines.append(f"- **Action Required:** {finding.recommendation}")
                lines.append("")
        else:
            lines.append("## Findings & Recommendations")
            lines.append("")
            lines.append("**No issues detected!** The repository adheres to all standard health checks.")
            lines.append("")

        # Passed checks in collapsible detail
        if result.passed_checks:
            lines.append("<details>")
            lines.append(f"<summary><strong>View all passed checks ({result.passed_count})</strong></summary>")
            lines.append("")
            for p in result.passed_checks:
                lines.append(f"- [x] `[{p.rule_id}]` **{p.title}**: {p.message}")
            lines.append("")
            lines.append("</details>")
            lines.append("")

        lines.append("---")
        lines.append("*Report generated automatically by [RepoDoctor](https://github.com/repodoctor/repodoctor).*")

        return "\n".join(lines)
