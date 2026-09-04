"""Unit tests for domain models."""

from pathlib import Path
import pytest

from repodoctor.models import (
    Category,
    Finding,
    PassedCheck,
    ScanResult,
    Severity,
    SkippedCheck,
)


def test_severity_penalties_and_ranks() -> None:
    assert Severity.INFO.default_penalty == 0
    assert Severity.LOW.default_penalty == 5
    assert Severity.MEDIUM.default_penalty == 10
    assert Severity.HIGH.default_penalty == 20
    assert Severity.CRITICAL.default_penalty == 30

    assert Severity.INFO.rank < Severity.LOW.rank < Severity.MEDIUM.rank < Severity.HIGH.rank < Severity.CRITICAL.rank


def test_category_weights_and_display() -> None:
    total_weights = sum(cat.default_weight for cat in Category)
    assert abs(total_weights - 1.0) < 1e-6
    assert Category.DOCUMENTATION.display_name == "Documentation"
    assert Category.SECURITY.display_name == "Security"


def test_finding_creation_and_defaults() -> None:
    f = Finding(
        rule_id="TST001",
        category=Category.TESTING,
        severity=Severity.HIGH,
        title="Test Title",
        message="Test Message",
        explanation="Test Explanation",
        recommendation="Test Recommendation",
        file_path="tests/",
    )
    assert f.score_penalty == 20
    assert f.to_dict()["rule_id"] == "TST001"
    assert f.to_dict()["severity"] == "HIGH"
    assert f.to_dict()["score_penalty"] == 20


def test_passed_and_skipped_checks() -> None:
    p = PassedCheck(rule_id="DOC001", category=Category.DOCUMENTATION, title="README", message="OK")
    assert p.to_dict() == {
        "rule_id": "DOC001",
        "category": "DOCUMENTATION",
        "title": "README",
        "message": "OK",
    }

    s = SkippedCheck(rule_id="PRJ002", category=Category.PROJECT, title="Pyproject", reason="Not Python")
    assert s.to_dict() == {
        "rule_id": "PRJ002",
        "category": "PROJECT",
        "title": "Pyproject",
        "reason": "Not Python",
    }


def test_scan_result_helpers() -> None:
    crit_finding = Finding(
        rule_id="SEC001",
        category=Category.SECURITY,
        severity=Severity.CRITICAL,
        title="Secret",
        message="Secret found",
        explanation="Bad",
        recommendation="Fix",
    )
    med_finding = Finding(
        rule_id="PRJ001",
        category=Category.PROJECT,
        severity=Severity.MEDIUM,
        title="Gitignore",
        message="No gitignore",
        explanation="Bad",
        recommendation="Fix",
    )
    passed = PassedCheck(rule_id="DOC001", category=Category.DOCUMENTATION, title="README", message="OK")

    res = ScanResult(
        target_path=Path("/tmp/repo"),
        overall_score=75,
        category_scores={Category.SECURITY: 70, Category.PROJECT: 90},
        findings=[crit_finding, med_finding],
        passed_checks=[passed],
    )

    assert res.passed_count == 1
    assert res.findings_count == 2
    assert len(res.findings_by_severity(Severity.CRITICAL)) == 1
    assert len(res.findings_by_severity(Severity.LOW)) == 0
    assert len(res.findings_by_category(Category.SECURITY)) == 1

    d = res.to_dict()
    assert d["overall_score"] == 75
    assert d["summary"]["critical"] == 1
    assert d["summary"]["medium"] == 1
    assert d["summary"]["passed"] == 1
