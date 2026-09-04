"""Integration tests for the scanner engine."""

from pathlib import Path
import pytest

from repodoctor.config import RepoDoctorConfig
from repodoctor.models import Category, Severity
from repodoctor.scanner import RepositoryScanner


def test_scanner_on_empty_repo(tmp_path: Path) -> None:
    scanner = RepositoryScanner()
    result = scanner.scan(tmp_path)

    assert result.target_path == tmp_path.resolve()
    assert 70 <= result.overall_score <= 85
    assert result.findings_count >= 5
    assert "duration_seconds" in result.metadata
    assert result.metadata["files_indexed"] == 0


def test_scanner_on_healthy_repo(tmp_path: Path) -> None:
    # Set up a healthy repository
    (tmp_path / "README.md").write_text(
        "# Healthy Project\n\nThis is a full description of the project.\n\n"
        "## Installation\npip install myproject\n\n## Usage\npython -m myproject",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT License Copyright 2026", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing Guide", encoding="utf-8")
    (tmp_path / "CODE_OF_CONDUCT.md").write_text("# Code of Conduct", encoding="utf-8")
    (tmp_path / "SECURITY.md").write_text("# Security Policy", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text("# Changelog", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("*.pyc\n__pycache__/\n.env\n.env.*\n", encoding="utf-8")

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "pkg").mkdir()
    (tmp_path / "src" / "pkg" / "__init__.py").write_text("", encoding="utf-8")

    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='pkg'\n[tool.pytest.ini_options]\ntestpaths=['tests']",
        encoding="utf-8",
    )

    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_pkg.py").write_text("def test_ok(): pass", encoding="utf-8")

    wf_dir = tmp_path / ".github" / "workflows"
    wf_dir.mkdir(parents=True)
    (wf_dir / "ci.yml").write_text("name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest", encoding="utf-8")

    template_dir = tmp_path / ".github" / "ISSUE_TEMPLATE"
    template_dir.mkdir(parents=True)
    (template_dir / "bug.yml").write_text("name: Bug", encoding="utf-8")

    scanner = RepositoryScanner()
    result = scanner.scan(tmp_path)

    # Repository has all requirements -> score should be 100
    assert result.overall_score == 100
    assert result.findings_count == 0
    assert result.passed_count >= 15


def test_scanner_with_ignored_rules(tmp_path: Path) -> None:
    # Disabling DOC001 (README rule) in an empty repo
    config = RepoDoctorConfig(ignore_rules=["DOC001"])
    scanner = RepositoryScanner(config=config)
    result = scanner.scan(tmp_path)

    # DOC001 should be in skipped_checks, not findings
    assert any(s.rule_id == "DOC001" for s in result.skipped_checks)
    assert not any(f.rule_id == "DOC001" for f in result.findings)
