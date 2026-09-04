"""Unit tests for open source readiness rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.opensource import (
    ChangelogRule,
    CodeOfConductRule,
    ContributingGuideRule,
    LicenseExistsRule,
    SecurityPolicyRule,
)


def test_license_rule(tmp_path: Path) -> None:
    rule = LicenseExistsRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "LICENSE").write_text("MIT License", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_contributing_rule(tmp_path: Path) -> None:
    rule = ContributingGuideRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_code_of_conduct_rule(tmp_path: Path) -> None:
    rule = CodeOfConductRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "CODE_OF_CONDUCT.md").write_text("# Code of Conduct", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_security_policy_rule(tmp_path: Path) -> None:
    rule = SecurityPolicyRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "SECURITY.md").write_text("# Security Policy", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_changelog_rule(tmp_path: Path) -> None:
    rule = ChangelogRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "CHANGELOG.md").write_text("# Changelog", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed
