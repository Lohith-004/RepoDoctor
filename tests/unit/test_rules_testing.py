"""Unit tests for testing health rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.testing import (
    TestConfigurationRule,
    TestFilesRule,
    TestsDirectoryRule,
)


def test_tests_directory_rule(tmp_path: Path) -> None:
    rule = TestsDirectoryRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "tests").mkdir()
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_test_files_rule(tmp_path: Path) -> None:
    rule = TestFilesRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_sample.py").write_text("def test_ok(): pass", encoding="utf-8")
    ctx2 = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx2)
    assert res.is_passed
    assert "Found 1 test file" in res.passed[0].message


def test_test_configuration_rule(tmp_path: Path) -> None:
    rule = TestConfigurationRule()

    # Empty repo without python/tests trait -> applies_to is False
    ctx_empty = RepositoryContext(tmp_path)
    assert not rule.applies_to(ctx_empty)

    # Add python file to make it apply
    (tmp_path / "app.py").write_text("x = 1", encoding="utf-8")
    ctx_py = RepositoryContext(tmp_path)
    assert rule.applies_to(ctx_py)
    assert rule.evaluate(ctx_py).is_failed

    # Add pytest configuration in pyproject.toml
    (tmp_path / "pyproject.toml").write_text("[tool.pytest.ini_options]\nminversion = '8.0'", encoding="utf-8")
    ctx_configured = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_configured).is_passed
