"""Security health rules: obvious secret files, .gitignore secrets coverage, and static audit notice."""

from __future__ import annotations

import fnmatch
from pathlib import Path

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


SENSITIVE_PATTERNS = [
    ".env",
    ".env.local",
    ".env.development",
    ".env.production",
    ".env.staging",
    "id_rsa",
    "id_rsa.pub",
    "id_ed25519",
    "id_dsa",
    "*.pem",
    "*.key",
    "*.pfx",
    "*.p12",
    "credentials.json",
    "service-account.json",
    "service_account.json",
    "client_secret*.json",
    "auth.json",
]

# Patterns that are standard documentation/example templates and safe to keep
SAFE_EXCLUSION_PATTERNS = [
    "*.example",
    "*.template",
    "*.sample",
    "*.dist",
    "*.default",
]


class SecretFilesRule(HealthRule):
    """Detects sensitive credential and environment files present in the repository."""

    rule_id = "SEC001"
    category = Category.SECURITY
    severity = Severity.CRITICAL
    title = "No secret or credential files detected"
    description = "Checks that sensitive credential files (.env, private keys, service account JSON) are not present in the repository."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        flagged_files: list[str] = []

        for rel_path in ctx.files:
            file_name = Path(rel_path).name.lower()

            # Skip safe templates (e.g. .env.example)
            if any(fnmatch.fnmatch(file_name, safe_pat) for safe_pat in SAFE_EXCLUSION_PATTERNS):
                continue

            for pattern in SENSITIVE_PATTERNS:
                if fnmatch.fnmatch(file_name, pattern.lower()) or fnmatch.fnmatch(rel_path.lower(), pattern.lower()):
                    flagged_files.append(rel_path)
                    break

        if flagged_files:
            sample = ", ".join(flagged_files[:3])
            more = f" and {len(flagged_files) - 3} more" if len(flagged_files) > 3 else ""
            return self.fail_result(
                message=f"Potential secret or credential file(s) detected: {sample}{more}.",
                explanation="Storing environment or credential files in the repository risks exposing private tokens, database passwords, and API keys.",
                recommendation="Remove these files immediately, rotate any compromised credentials, and ensure patterns like '.env' are in .gitignore.",
                file_path=flagged_files[0],
            )

        return self.pass_result("No obvious secret or credential files detected in the repository tree.")


class GitignoreSecretsRule(HealthRule):
    """Checks whether .gitignore explicitly ignores environment and credential files."""

    rule_id = "SEC002"
    category = Category.SECURITY
    severity = Severity.MEDIUM
    title = ".gitignore covers sensitive environment files"
    description = "Verifies that .gitignore includes rules to prevent accidental commits of .env files."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        if not ctx.file_exists(".gitignore"):
            return self.skip_result(".gitignore does not exist (evaluated under PRJ001).")

        content = ctx.read_text_safe(".gitignore") or ""
        lines = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith("#")]

        has_env_ignore = any(
            pattern in line for line in lines for pattern in [".env", "*.env", ".env*"]
        )

        if not has_env_ignore:
            return self.fail_result(
                message=".gitignore does not contain rules ignoring '.env' files.",
                explanation="Without an explicit ignore entry for environment files, local secrets and configurations risk being accidentally committed by developers.",
                recommendation="Add '.env' and '.env.*' (excluding examples) to your .gitignore file.",
                file_path=".gitignore",
            )

        return self.pass_result(".gitignore contains rules to ignore local environment files (.env).")


class SecurityDisclaimerRule(HealthRule):
    """Provides a realistic static analysis security disclaimer."""

    rule_id = "SEC003"
    category = Category.SECURITY
    severity = Severity.INFO
    title = "Static security scan scope"
    description = "Clarifies the scope and limitations of heuristic static repository health analysis."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        return self.pass_result(
            "Static repository inspection detects structural and known pattern risks. For complete security assurance, combine with runtime vulnerability scanning, SAST, and automated secret scanners (e.g. gitleaks, pip-audit)."
        )
