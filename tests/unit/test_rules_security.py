"""Unit tests for security rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.security import (
    GitignoreSecretsRule,
    SecretFilesRule,
    SecurityDisclaimerRule,
)


def test_secret_files_rule_detection(tmp_path: Path) -> None:
    rule = SecretFilesRule()

    # Clean repo -> pass
    ctx_clean = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_clean).is_passed

    # Safe template (.env.example) should NOT trigger a finding
    (tmp_path / ".env.example").write_text("DB_PASS=example", encoding="utf-8")
    ctx_template = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_template).is_passed

    # Committed .env -> CRITICAL failure
    (tmp_path / ".env").write_text("API_SECRET=12345", encoding="utf-8")
    ctx_leaked = RepositoryContext(tmp_path)
    res_leaked = rule.evaluate(ctx_leaked)
    assert res_leaked.is_failed
    assert "Potential secret" in res_leaked.findings[0].message
    assert res_leaked.findings[0].severity.value == "CRITICAL"


def test_secret_files_private_key_detection(tmp_path: Path) -> None:
    rule = SecretFilesRule()
    (tmp_path / "server.key").write_text("-----BEGIN PRIVATE KEY-----", encoding="utf-8")
    ctx = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx).is_failed


def test_gitignore_secrets_rule(tmp_path: Path) -> None:
    rule = GitignoreSecretsRule()

    # No gitignore -> skipped (handled by PRJ001)
    ctx_none = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_none).is_skipped

    # Gitignore missing .env -> fails
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("*.pyc\n__pycache__/", encoding="utf-8")
    ctx_no_env = RepositoryContext(tmp_path)
    res_no_env = rule.evaluate(ctx_no_env)
    assert res_no_env.is_failed
    assert "'.env'" in res_no_env.findings[0].message

    # Gitignore including .env -> passes
    gitignore.write_text("*.pyc\n.env\n.env.*\n", encoding="utf-8")
    ctx_has_env = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_has_env).is_passed


def test_security_disclaimer_rule(tmp_path: Path) -> None:
    rule = SecurityDisclaimerRule()
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed


def test_secret_files_rule_wording(tmp_path: Path) -> None:
    rule = SecretFilesRule()
    assert "committed" not in rule.title.lower()
    assert rule.title == "No secret or credential files detected"

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert "committed" not in res.passed[0].message.lower()

    # Present secret file
    (tmp_path / ".env").write_text("SECRET=1", encoding="utf-8")
    ctx_leak = RepositoryContext(tmp_path)
    res_leak = rule.evaluate(ctx_leak)
    assert res_leak.is_failed
    assert "committed" not in res_leak.findings[0].explanation.lower()
