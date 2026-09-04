"""Integration tests for reporting formatters."""

import json
from pathlib import Path
import pytest

from repodoctor.models import Category, Finding, PassedCheck, ScanResult, Severity
from repodoctor.reporting import get_reporter
from repodoctor.reporting.json import JsonReporter
from repodoctor.reporting.markdown import MarkdownReporter
from repodoctor.reporting.terminal import TerminalReporter


@pytest.fixture
def sample_result() -> ScanResult:
    finding = Finding(
        rule_id="DOC001",
        category=Category.DOCUMENTATION,
        severity=Severity.HIGH,
        title="Missing README",
        message="No README found.",
        explanation="Users need documentation.",
        recommendation="Create README.md.",
        file_path="README.md",
    )
    passed = PassedCheck(
        rule_id="OSS001",
        category=Category.OPEN_SOURCE,
        title="LICENSE",
        message="LICENSE file detected.",
    )
    return ScanResult(
        target_path=Path("/test/repo"),
        overall_score=85,
        category_scores={
            Category.DOCUMENTATION: 80,
            Category.OPEN_SOURCE: 100,
            Category.SECURITY: 100,
            Category.TESTING: 100,
            Category.PROJECT: 100,
            Category.GITHUB: 100,
            Category.HYGIENE: 100,
        },
        findings=[finding],
        passed_checks=[passed],
        metadata={"duration_seconds": 0.05, "files_indexed": 42},
    )


def test_terminal_reporter_no_color(sample_result: ScanResult) -> None:
    reporter = TerminalReporter(color=False, verbose=True)
    out = reporter.render(sample_result)

    assert "\033[" not in out  # No ANSI escapes
    assert "Overall Health Score:  85 / 100" in out
    assert "[HIGH] [DOC001] Missing README" in out
    assert "[PASS] [OSS001] LICENSE" in out


def test_terminal_reporter_with_color(sample_result: ScanResult) -> None:
    reporter = TerminalReporter(color=True)
    out = reporter.render(sample_result)

    assert "\033[" in out  # ANSI escapes present
    assert "RepoDoctor" in out
    assert "[DOC001]" in out


def test_json_reporter(sample_result: ScanResult) -> None:
    reporter = JsonReporter()
    out = reporter.render(sample_result)

    data = json.loads(out)
    assert data["overall_score"] == 85
    assert data["repodoctor_version"] == "0.1.0"
    assert data["summary"]["passed"] == 1
    assert data["summary"]["high"] == 1
    assert len(data["findings"]) == 1
    assert data["findings"][0]["rule_id"] == "DOC001"


def test_markdown_reporter(sample_result: ScanResult) -> None:
    reporter = MarkdownReporter()
    out = reporter.render(sample_result)

    assert "# RepoDoctor Repository Health Report" in out
    assert "**Overall Health Score:** **`85/100`**" in out
    assert "| Category | Score | Status |" in out
    assert "### [HIGH] `[DOC001]` Missing README" in out
    assert "<details>" in out
    assert "View all passed checks (1)" in out


def test_get_reporter_factory() -> None:
    assert isinstance(get_reporter("terminal"), TerminalReporter)
    assert isinstance(get_reporter("json"), JsonReporter)
    assert isinstance(get_reporter("markdown"), MarkdownReporter)
    assert isinstance(get_reporter("md"), MarkdownReporter)

    with pytest.raises(ValueError):
        get_reporter("invalid_fmt")
