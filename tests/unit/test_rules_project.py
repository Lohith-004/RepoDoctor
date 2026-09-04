"""Unit tests for project structure rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.project import (
    GitignoreRule,
    PackageLayoutRule,
    PyprojectTomlRule,
)


def test_gitignore_rule(tmp_path: Path) -> None:
    rule = GitignoreRule()

    # Missing .gitignore -> fail
    ctx_none = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_none).is_failed

    # Empty .gitignore -> fail
    (tmp_path / ".gitignore").write_text("# only comment\n\n", encoding="utf-8")
    ctx_empty = RepositoryContext(tmp_path)
    res_empty = rule.evaluate(ctx_empty)
    assert res_empty.is_failed
    assert "empty" in res_empty.findings[0].message

    # Valid .gitignore with patterns -> pass
    (tmp_path / ".gitignore").write_text("*.pyc\n__pycache__/\n.env", encoding="utf-8")
    ctx_valid = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_valid).is_passed


def test_pyproject_toml_rule(tmp_path: Path) -> None:
    rule = PyprojectTomlRule()

    # Non-Python repo -> does not apply
    ctx_plain = RepositoryContext(tmp_path)
    assert not rule.applies_to(ctx_plain)

    # Python repo without pyproject.toml -> applies and fails
    (tmp_path / "setup.py").write_text("import setuptools", encoding="utf-8")
    ctx_py = RepositoryContext(tmp_path)
    assert rule.applies_to(ctx_py)
    assert rule.evaluate(ctx_py).is_failed

    # With pyproject.toml -> passes
    (tmp_path / "pyproject.toml").write_text("[project]\nname='app'", encoding="utf-8")
    ctx_pyproj = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_pyproj).is_passed


def test_package_layout_rule(tmp_path: Path) -> None:
    rule = PackageLayoutRule()

    # Create python file in root (flat layout)
    (tmp_path / "main.py").write_text("x = 1", encoding="utf-8")
    ctx_flat = RepositoryContext(tmp_path)
    assert rule.applies_to(ctx_flat)
    assert rule.evaluate(ctx_flat).is_failed

    # Create src/ layout -> pass
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "pkg").mkdir()
    (tmp_path / "src" / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    ctx_src = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_src).is_passed
