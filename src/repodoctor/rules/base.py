"""Base abstraction for modular repository health rules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Sequence

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Finding, PassedCheck, Severity, SkippedCheck


@dataclass
class RuleEvaluation:
    """The result of executing a single health rule."""

    rule_id: str
    findings: list[Finding] = field(default_factory=list)
    passed: list[PassedCheck] = field(default_factory=list)
    skipped: list[SkippedCheck] = field(default_factory=list)

    @property
    def is_passed(self) -> bool:
        """True if check produced at least one pass and no findings."""
        return len(self.passed) > 0 and len(self.findings) == 0

    @property
    def is_failed(self) -> bool:
        """True if check produced at least one finding."""
        return len(self.findings) > 0

    @property
    def is_skipped(self) -> bool:
        """True if check was skipped."""
        return len(self.skipped) > 0


class HealthRule(ABC):
    """Abstract base class for all repository health rules."""

    rule_id: str
    category: Category
    severity: Severity
    title: str
    description: str

    def applies_to(self, ctx: RepositoryContext) -> bool:
        """Determine if this rule applies to the given repository. Default is True."""
        return True

    @abstractmethod
    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        """Evaluate repository state and return findings, passed checks, or skipped status."""
        raise NotImplementedError

    def create_finding(
        self,
        message: str,
        explanation: str,
        recommendation: str,
        file_path: str | None = None,
        severity: Severity | None = None,
        score_penalty: int | None = None,
    ) -> Finding:
        """Helper to create a finding with default rule attributes."""
        return Finding(
            rule_id=self.rule_id,
            category=self.category,
            severity=severity or self.severity,
            title=self.title,
            message=message,
            explanation=explanation,
            recommendation=recommendation,
            file_path=file_path,
            score_penalty=score_penalty,
        )

    def create_pass(self, message: str) -> PassedCheck:
        """Helper to create a passed check with default rule attributes."""
        return PassedCheck(
            rule_id=self.rule_id,
            category=self.category,
            title=self.title,
            message=message,
        )

    def create_skip(self, reason: str) -> SkippedCheck:
        """Helper to create a skipped check."""
        return SkippedCheck(
            rule_id=self.rule_id,
            category=self.category,
            title=self.title,
            reason=reason,
        )

    def pass_result(self, message: str) -> RuleEvaluation:
        """Helper to return an evaluation with a single passed check."""
        return RuleEvaluation(
            rule_id=self.rule_id,
            passed=[self.create_pass(message)],
        )

    def fail_result(
        self,
        message: str,
        explanation: str,
        recommendation: str,
        file_path: str | None = None,
        severity: Severity | None = None,
        score_penalty: int | None = None,
    ) -> RuleEvaluation:
        """Helper to return an evaluation with a single finding."""
        finding = self.create_finding(
            message=message,
            explanation=explanation,
            recommendation=recommendation,
            file_path=file_path,
            severity=severity,
            score_penalty=score_penalty,
        )
        return RuleEvaluation(
            rule_id=self.rule_id,
            findings=[finding],
        )

    def skip_result(self, reason: str) -> RuleEvaluation:
        """Helper to return an evaluation with a single skipped check."""
        return RuleEvaluation(
            rule_id=self.rule_id,
            skipped=[self.create_skip(reason)],
        )
