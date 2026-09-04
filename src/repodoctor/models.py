"""Core domain models for RepoDoctor."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class Severity(str, Enum):
    """Severity levels for health check findings with corresponding score penalty."""

    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

    @property
    def default_penalty(self) -> int:
        """Default score deduction points for this severity."""
        penalties = {
            Severity.INFO: 0,
            Severity.LOW: 5,
            Severity.MEDIUM: 10,
            Severity.HIGH: 20,
            Severity.CRITICAL: 30,
        }
        return penalties[self]

    @property
    def rank(self) -> int:
        """Sorting rank for severity ordering (higher is more critical)."""
        ranks = {
            Severity.INFO: 1,
            Severity.LOW: 2,
            Severity.MEDIUM: 3,
            Severity.HIGH: 4,
            Severity.CRITICAL: 5,
        }
        return ranks[self]


class Category(str, Enum):
    """Categories of repository health rules."""

    DOCUMENTATION = "DOCUMENTATION"
    TESTING = "TESTING"
    SECURITY = "SECURITY"
    PROJECT = "PROJECT"
    OPEN_SOURCE = "OPEN_SOURCE"
    GITHUB = "GITHUB"
    HYGIENE = "HYGIENE"

    @property
    def display_name(self) -> str:
        """Human-readable display name for category."""
        display_names = {
            Category.DOCUMENTATION: "Documentation",
            Category.TESTING: "Testing",
            Category.SECURITY: "Security",
            Category.PROJECT: "Project Structure",
            Category.OPEN_SOURCE: "Open Source",
            Category.GITHUB: "GitHub Automation",
            Category.HYGIENE: "Repository Hygiene",
        }
        return display_names[self]

    @property
    def default_weight(self) -> float:
        """Relative weight of this category in the overall score calculation."""
        weights = {
            Category.SECURITY: 0.20,
            Category.TESTING: 0.20,
            Category.DOCUMENTATION: 0.15,
            Category.OPEN_SOURCE: 0.15,
            Category.PROJECT: 0.15,
            Category.GITHUB: 0.10,
            Category.HYGIENE: 0.05,
        }
        return weights[self]


@dataclass(frozen=True)
class Finding:
    """Represents an issue, risk, or area for improvement discovered in a repository."""

    rule_id: str
    category: Category
    severity: Severity
    title: str
    message: str
    explanation: str
    recommendation: str
    file_path: str | None = None
    score_penalty: int | None = None

    def __post_init__(self) -> None:
        if self.score_penalty is None:
            # dataclass is frozen, use object.__setattr__
            object.__setattr__(self, "score_penalty", self.severity.default_penalty)

    def to_dict(self) -> dict[str, Any]:
        """Convert finding to dictionary."""
        return {
            "rule_id": self.rule_id,
            "category": self.category.value,
            "severity": self.severity.value,
            "title": self.title,
            "message": self.message,
            "explanation": self.explanation,
            "recommendation": self.recommendation,
            "file_path": self.file_path,
            "score_penalty": self.score_penalty,
        }


@dataclass(frozen=True)
class PassedCheck:
    """Represents a successfully passed health check."""

    rule_id: str
    category: Category
    title: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        """Convert passed check to dictionary."""
        return {
            "rule_id": self.rule_id,
            "category": self.category.value,
            "title": self.title,
            "message": self.message,
        }


@dataclass(frozen=True)
class SkippedCheck:
    """Represents a rule that was skipped (e.g. not applicable to project type)."""

    rule_id: str
    category: Category
    title: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        """Convert skipped check to dictionary."""
        return {
            "rule_id": self.rule_id,
            "category": self.category.value,
            "title": self.title,
            "reason": self.reason,
        }


@dataclass
class ScanResult:
    """Overall outcome of a repository health scan."""

    target_path: Path
    overall_score: int
    category_scores: dict[Category, int]
    findings: list[Finding] = field(default_factory=list)
    passed_checks: list[PassedCheck] = field(default_factory=list)
    skipped_checks: list[SkippedCheck] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def passed_count(self) -> int:
        """Count of passed checks."""
        return len(self.passed_checks)

    @property
    def findings_count(self) -> int:
        """Count of findings."""
        return len(self.findings)

    def findings_by_severity(self, severity: Severity) -> list[Finding]:
        """Return findings filtered by severity."""
        return [f for f in self.findings if f.severity == severity]

    def findings_by_category(self, category: Category) -> list[Finding]:
        """Return findings filtered by category."""
        return [f for f in self.findings if f.category == category]

    def to_dict(self) -> dict[str, Any]:
        """Serialize result to a clean dictionary structure."""
        return {
            "target_path": str(self.target_path.resolve()),
            "overall_score": self.overall_score,
            "category_scores": {
                cat.value: score for cat, score in self.category_scores.items()
            },
            "summary": {
                "total_checks": len(self.passed_checks) + len(self.findings) + len(self.skipped_checks),
                "passed": len(self.passed_checks),
                "findings_total": len(self.findings),
                "critical": len(self.findings_by_severity(Severity.CRITICAL)),
                "high": len(self.findings_by_severity(Severity.HIGH)),
                "medium": len(self.findings_by_severity(Severity.MEDIUM)),
                "low": len(self.findings_by_severity(Severity.LOW)),
                "info": len(self.findings_by_severity(Severity.INFO)),
                "skipped": len(self.skipped_checks),
            },
            "findings": [f.to_dict() for f in self.findings],
            "passed_checks": [p.to_dict() for p in self.passed_checks],
            "skipped_checks": [s.to_dict() for s in self.skipped_checks],
            "metadata": self.metadata,
        }
