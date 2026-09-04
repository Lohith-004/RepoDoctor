"""Unit tests for GitHub automation rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.github import (
    CIWorkflowRule,
    GitHubDirectoryRule,
    IssueTemplatesRule,
    WorkflowStructureRule,
)


def test_github_directory_rule(tmp_path: Path) -> None:
    rule = GitHubDirectoryRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    (tmp_path / ".github").mkdir()
    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_ci_workflow_rule(tmp_path: Path) -> None:
    rule = CIWorkflowRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    wf_dir = tmp_path / ".github" / "workflows"
    wf_dir.mkdir(parents=True)
    (wf_dir / "ci.yml").write_text("name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n", encoding="utf-8")

    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed


def test_workflow_structure_rule(tmp_path: Path) -> None:
    rule = WorkflowStructureRule()

    # No workflows -> skipped
    ctx_none = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_none).is_skipped

    wf_dir = tmp_path / ".github" / "workflows"
    wf_dir.mkdir(parents=True)

    # Empty workflow file -> fails
    (wf_dir / "ci.yml").write_text("", encoding="utf-8")
    ctx_empty = RepositoryContext(tmp_path)
    res_empty = rule.evaluate(ctx_empty)
    assert res_empty.is_failed
    assert "empty file" in res_empty.findings[0].message

    # Missing 'jobs' key -> fails
    (wf_dir / "ci.yml").write_text("name: CI\non: [push]\n", encoding="utf-8")
    ctx_partial = RepositoryContext(tmp_path)
    res_partial = rule.evaluate(ctx_partial)
    assert res_partial.is_failed
    assert "'jobs'" in res_partial.findings[0].message

    # Complete workflow -> passes
    (wf_dir / "ci.yml").write_text("name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n", encoding="utf-8")
    ctx_good = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_good).is_passed


def test_issue_templates_rule(tmp_path: Path) -> None:
    rule = IssueTemplatesRule()
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed

    template_dir = tmp_path / ".github" / "ISSUE_TEMPLATE"
    template_dir.mkdir(parents=True)
    (template_dir / "bug_report.yml").write_text("name: Bug", encoding="utf-8")

    ctx2 = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx2).is_passed
