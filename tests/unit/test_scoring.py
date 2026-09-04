"""Unit tests for scoring calculations."""

import pytest

from repodoctor.models import Category, Finding, Severity
from repodoctor.scoring import calculate_category_scores, calculate_overall_score


def test_perfect_score_when_no_findings() -> None:
    cat_scores = calculate_category_scores([])
    for cat in Category:
        assert cat_scores[cat] == 100

    overall = calculate_overall_score(cat_scores)
    assert overall == 100


def test_category_deductions_and_floor() -> None:
    findings = [
        Finding(
            rule_id="SEC001",
            category=Category.SECURITY,
            severity=Severity.CRITICAL,
            title="Secret",
            message="msg",
            explanation="exp",
            recommendation="rec",
            score_penalty=30,
        ),
        Finding(
            rule_id="SEC002",
            category=Category.SECURITY,
            severity=Severity.HIGH,
            title="Secret 2",
            message="msg",
            explanation="exp",
            recommendation="rec",
            score_penalty=20,
        ),
    ]

    cat_scores = calculate_category_scores(findings)
    # Security started at 100 - (30 + 20) = 50
    assert cat_scores[Category.SECURITY] == 50
    # Other categories should remain 100
    assert cat_scores[Category.DOCUMENTATION] == 100


def test_category_score_cannot_be_negative() -> None:
    # Add findings exceeding 100 points
    findings = [
        Finding(
            rule_id=f"CRIT{i}",
            category=Category.SECURITY,
            severity=Severity.CRITICAL,
            title=f"Crit {i}",
            message="msg",
            explanation="exp",
            recommendation="rec",
            score_penalty=30,
        )
        for i in range(5)  # 5 * 30 = 150 points
    ]

    cat_scores = calculate_category_scores(findings)
    assert cat_scores[Category.SECURITY] == 0


def test_overall_score_weighted_average() -> None:
    # Suppose Security is 50, all others are 100
    cat_scores = {cat: 100 for cat in Category}
    cat_scores[Category.SECURITY] = 50

    # Security weight is 20% (0.20), others make up 80% (0.80)
    # Expected overall = (50 * 0.20) + (100 * 0.80) = 10 + 80 = 90
    overall = calculate_overall_score(cat_scores)
    assert overall == 90


def test_overall_score_empty_or_zero() -> None:
    assert calculate_overall_score({}) == 0
    zero_scores = {cat: 0 for cat in Category}
    assert calculate_overall_score(zero_scores) == 0


def test_category_score_deterministic_order() -> None:
    # Pass evaluated categories as a set
    cats_set = set(Category)
    scores = calculate_category_scores([], evaluated_categories=cats_set)
    # Must preserve canonical Category enum declaration order
    assert list(scores.keys()) == list(Category)
