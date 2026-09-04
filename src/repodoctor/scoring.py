"""Deterministic, explainable health scoring system."""

from __future__ import annotations

from repodoctor.models import Category, Finding, PassedCheck, Severity, SkippedCheck


def calculate_category_scores(
    findings: list[Finding],
    evaluated_categories: set[Category] | None = None,
) -> dict[Category, int]:
    """Calculate 0-100 scores for each category based on finding penalties.

    Each category starts at 100 points. Penalties for discovered findings are subtracted:
    - CRITICAL: -30
    - HIGH: -20
    - MEDIUM: -10
    - LOW: -5
    - INFO: -0

    Category score is bounded between 0 and 100.
    """
    scores: dict[Category, int] = {}
    all_categories = [c for c in Category if c in evaluated_categories] if evaluated_categories is not None else list(Category)

    # Group penalties by category
    penalties_by_cat: dict[Category, int] = {cat: 0 for cat in all_categories}
    for finding in findings:
        cat = finding.category
        if cat in penalties_by_cat:
            penalty = finding.score_penalty if finding.score_penalty is not None else finding.severity.default_penalty
            penalties_by_cat[cat] += penalty

    for cat in all_categories:
        score = max(0, 100 - penalties_by_cat[cat])
        scores[cat] = score

    return scores


def calculate_overall_score(
    category_scores: dict[Category, int],
    custom_weights: dict[Category, float] | None = None,
) -> int:
    """Calculate overall weighted health score (0-100) from category scores.

    The overall score is the weighted average of category scores.
    Categories with default weights:
    - Security: 20%
    - Testing: 20%
    - Documentation: 15%
    - Open Source: 15%
    - Project Structure: 15%
    - GitHub Automation: 10%
    - Hygiene: 5%
    """
    if not category_scores:
        return 0

    total_weight = 0.0
    weighted_sum = 0.0

    for cat, score in category_scores.items():
        weight = (custom_weights.get(cat) if custom_weights else None) or cat.default_weight
        weighted_sum += score * weight
        total_weight += weight

    if total_weight <= 0:
        return 0

    overall = round(weighted_sum / total_weight)
    return max(0, min(100, int(overall)))
