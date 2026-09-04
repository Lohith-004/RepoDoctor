"""Repository health scanner engine."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from repodoctor.config import RepoDoctorConfig
from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Finding, PassedCheck, ScanResult, Severity, SkippedCheck
from repodoctor.rules import get_default_rules
from repodoctor.rules.base import HealthRule
from repodoctor.scoring import calculate_category_scores, calculate_overall_score


class RepositoryScanner:
    """Orchestrates repository context creation, rule execution, and score computation."""

    def __init__(
        self,
        rules: Sequence[HealthRule] | None = None,
        config: RepoDoctorConfig | None = None,
    ) -> None:
        self.rules: list[HealthRule] = list(rules) if rules is not None else get_default_rules()
        self.config: RepoDoctorConfig = config or RepoDoctorConfig()

    def scan(self, target_path: Path | str) -> ScanResult:
        """Execute repository health analysis on the given directory."""
        start_time = time.perf_counter()
        scan_timestamp = datetime.now(timezone.utc).isoformat()

        # Build repository context
        ignored = None
        if self.config.ignored_dirs:
            from repodoctor.context import DEFAULT_IGNORED_DIRS
            ignored = DEFAULT_IGNORED_DIRS.union(self.config.ignored_dirs)

        ctx = RepositoryContext(root_path=target_path, ignored_dirs=ignored)

        findings: list[Finding] = []
        passed_checks: list[PassedCheck] = []
        skipped_checks: list[SkippedCheck] = []
        evaluated_categories: set[Category] = set()

        # Run health rules
        for rule in self.rules:
            # Check if ignored by configuration
            if rule.rule_id in self.config.ignore_rules:
                skipped_checks.append(
                    SkippedCheck(
                        rule_id=rule.rule_id,
                        category=rule.category,
                        title=rule.title,
                        reason="Rule disabled by configuration.",
                    )
                )
                continue

            # Check if rule applies to this repository
            try:
                if not rule.applies_to(ctx):
                    skipped_checks.append(
                        SkippedCheck(
                            rule_id=rule.rule_id,
                            category=rule.category,
                            title=rule.title,
                            reason="Rule is not applicable to this project type.",
                        )
                    )
                    continue
            except Exception as e:
                # Guard against bug in applies_to
                skipped_checks.append(
                    SkippedCheck(
                        rule_id=rule.rule_id,
                        category=rule.category,
                        title=rule.title,
                        reason=f"Error evaluating rule applicability: {e}",
                    )
                )
                continue

            evaluated_categories.add(rule.category)

            # Evaluate rule safely
            try:
                result = rule.evaluate(ctx)
                findings.extend(result.findings)
                passed_checks.extend(result.passed)
                skipped_checks.extend(result.skipped)
            except Exception as exc:
                # Rule execution failure - record as finding so developer knows
                findings.append(
                    Finding(
                        rule_id=rule.rule_id,
                        category=rule.category,
                        severity=Severity.LOW,
                        title=rule.title,
                        message=f"Rule evaluation encountered unexpected error: {exc}",
                        explanation="A health check could not complete its inspection due to an internal error.",
                        recommendation="Please report this issue to the RepoDoctor issue tracker.",
                        score_penalty=0,
                    )
                )

        # Compute scoring
        category_scores = calculate_category_scores(findings, evaluated_categories=evaluated_categories)
        overall_score = calculate_overall_score(category_scores)

        duration = time.perf_counter() - start_time

        metadata = {
            "timestamp": scan_timestamp,
            "duration_seconds": round(duration, 4),
            "files_indexed": ctx.total_files_indexed,
            "is_python": ctx.is_python,
            "is_git": ctx.is_git,
            "has_github": ctx.has_github,
        }

        return ScanResult(
            target_path=ctx.root_path,
            overall_score=overall_score,
            category_scores=category_scores,
            findings=findings,
            passed_checks=passed_checks,
            skipped_checks=skipped_checks,
            metadata=metadata,
        )
