"""Documentation health checks: README existence, substance, and usage guidance."""

from __future__ import annotations

import re

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


README_CANDIDATES = [
    "README.md",
    "README.rst",
    "README.txt",
    "README",
]

USAGE_KEYWORDS = [
    "install",
    "installation",
    "getting started",
    "quickstart",
    "quick start",
    "usage",
    "how to use",
    "how to run",
    "setup",
]


class ReadmeExistsRule(HealthRule):
    """Checks whether the repository contains a README file."""

    rule_id = "DOC001"
    category = Category.DOCUMENTATION
    severity = Severity.HIGH
    title = "README file exists"
    description = "Checks that a README file is present in the repository root."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        readme_path = ctx.find_first_matching(README_CANDIDATES)
        if readme_path:
            return self.pass_result(f"README file detected ({readme_path}).")

        return self.fail_result(
            message="No README file was found in the repository root.",
            explanation="A README is the primary entry point for developers and contributors exploring the codebase.",
            recommendation="Create a README.md in the root directory providing project overview, installation, and usage.",
            file_path="README.md",
        )


class ReadmeContentRule(HealthRule):
    """Checks whether the README contains substantive information rather than placeholder text."""

    rule_id = "DOC002"
    category = Category.DOCUMENTATION
    severity = Severity.MEDIUM
    title = "README has substantive content"
    description = "Checks that the README is not empty or a short placeholder."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        readme_path = ctx.find_first_matching(README_CANDIDATES)
        if not readme_path:
            return self.skip_result("README file does not exist (evaluated under DOC001).")

        content = ctx.read_text_safe(readme_path)
        if not content or len(content.strip()) < 100:
            char_count = len(content.strip()) if content else 0
            return self.fail_result(
                message=f"README file is suspiciously brief ({char_count} characters).",
                explanation="Placeholder or minimal READMEs fail to provide essential context for developers.",
                recommendation="Expand the README with project description, prerequisites, and features.",
                file_path=readme_path,
            )

        return self.pass_result(f"README contains substantive content ({len(content.strip())} characters).")


class ReadmeUsageRule(HealthRule):
    """Checks whether the README contains installation, quickstart, or usage instructions."""

    rule_id = "DOC003"
    category = Category.DOCUMENTATION
    severity = Severity.LOW
    title = "README contains installation or usage guidance"
    description = "Checks that the README explains how to install, configure, or run the project."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        readme_path = ctx.find_first_matching(README_CANDIDATES)
        if not readme_path:
            return self.skip_result("README file does not exist (evaluated under DOC001).")

        content = ctx.read_text_safe(readme_path)
        if not content:
            return self.skip_result("README content could not be read.")

        lower_content = content.lower()
        found_keywords = [kw for kw in USAGE_KEYWORDS if kw in lower_content]

        if not found_keywords:
            return self.fail_result(
                message="README does not appear to contain installation or usage instructions.",
                explanation="Users and contributors need actionable instructions on how to install and execute the project.",
                recommendation="Add an 'Installation' or 'Usage' section with step-by-step instructions.",
                file_path=readme_path,
            )

        return self.pass_result(
            f"README includes usage/installation guidance (matched: {', '.join(found_keywords[:3])})."
        )
