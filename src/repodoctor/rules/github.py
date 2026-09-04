"""GitHub automation rules: .github directory, workflows, workflow structure, and templates."""

from __future__ import annotations

import re
from pathlib import Path

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


class GitHubDirectoryRule(HealthRule):
    """Checks whether a .github directory exists."""

    rule_id = "GH001"
    category = Category.GITHUB
    severity = Severity.INFO
    title = ".github directory exists"
    description = "Checks that a .github directory is present for hosting automation workflows and templates."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        if ctx.has_github:
            return self.pass_result(".github directory detected.")

        return self.fail_result(
            message="No .github directory found in repository root.",
            explanation="The .github directory hosts GitHub-specific configurations including CI/CD workflows, issue templates, and community health files.",
            recommendation="Create a .github directory for GitHub Actions workflows and issue templates.",
            file_path=".github/",
        )


class CIWorkflowRule(HealthRule):
    """Checks whether GitHub Actions workflows exist."""

    rule_id = "GH002"
    category = Category.GITHUB
    severity = Severity.HIGH
    title = "CI/CD workflow exists"
    description = "Verifies that at least one GitHub Actions workflow is configured in .github/workflows/."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        workflows = [
            f for f in ctx.files
            if f.startswith(".github/workflows/") and (f.endswith(".yml") or f.endswith(".yaml"))
        ]

        if workflows:
            names = ", ".join(Path(w).name for w in workflows[:3])
            more = f" and {len(workflows) - 3} more" if len(workflows) > 3 else ""
            return self.pass_result(f"Found {len(workflows)} workflow file(s) ({names}{more}).")

        return self.fail_result(
            message="No GitHub Actions workflow files found in .github/workflows/.",
            explanation="Automated CI/CD workflows run test suites, linting, and build steps automatically on pull requests and pushes.",
            recommendation="Create a workflow file (e.g. .github/workflows/ci.yml) to automate tests and checks.",
            file_path=".github/workflows/",
        )


class WorkflowStructureRule(HealthRule):
    """Checks that GitHub Actions workflow files contain standard top-level keys."""

    rule_id = "GH003"
    category = Category.GITHUB
    severity = Severity.MEDIUM
    title = "Workflow files appear structurally valid"
    description = "Checks that workflow files in .github/workflows/ contain standard 'on' and 'jobs' definitions."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        workflows = [
            f for f in ctx.files
            if f.startswith(".github/workflows/") and (f.endswith(".yml") or f.endswith(".yaml"))
        ]

        if not workflows:
            return self.skip_result("No workflow files found (evaluated under GH002).")

        malformed: list[str] = []
        for wf_path in workflows:
            content = ctx.read_text_safe(wf_path)
            if not content or not content.strip():
                malformed.append(f"{wf_path} (empty file)")
                continue

            # Check for essential top-level GitHub Actions keys
            has_on = bool(re.search(r"^(?:on|['\"]on['\"])\s*:", content, re.MULTILINE))
            has_jobs = bool(re.search(r"^jobs\s*:", content, re.MULTILINE))

            if not (has_on and has_jobs):
                missing = []
                if not has_on:
                    missing.append("'on'")
                if not has_jobs:
                    missing.append("'jobs'")
                malformed.append(f"{wf_path} (missing: {', '.join(missing)})")

        if malformed:
            return self.fail_result(
                message=f"One or more workflow files appear structurally incomplete: {', '.join(malformed)}.",
                explanation="GitHub Actions workflows require an event trigger ('on:') and at least one job definition ('jobs:').",
                recommendation="Ensure all workflow YAML files define both 'on:' event triggers and 'jobs:'.",
            )

        return self.pass_result("All workflow YAML files contain required top-level trigger and job definitions.")


class IssueTemplatesRule(HealthRule):
    """Checks whether GitHub issue or pull request templates exist."""

    rule_id = "GH004"
    category = Category.GITHUB
    severity = Severity.LOW
    title = "Issue or pull request templates exist"
    description = "Checks for issue templates or PR templates in .github/."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        template_indicators = [
            ".github/PULL_REQUEST_TEMPLATE.md",
            ".github/pull_request_template.md",
        ]
        has_direct_pr_template = any(ctx.file_exists(t) for t in template_indicators)

        has_issue_template_dir = ctx.dir_exists(".github/ISSUE_TEMPLATE") or ctx.dir_exists(".github/issue_template")
        issue_templates = [
            f for f in ctx.files
            if f.startswith(".github/ISSUE_TEMPLATE/") or f.startswith(".github/issue_template/")
        ]

        if has_direct_pr_template or (has_issue_template_dir and issue_templates):
            items = []
            if has_direct_pr_template:
                items.append("PR template")
            if issue_templates:
                items.append(f"{len(issue_templates)} issue template(s)")
            return self.pass_result(f"GitHub templates detected ({', '.join(items)}).")

        return self.fail_result(
            message="No issue templates or pull request template detected in .github/.",
            explanation="Templates guide contributors to provide necessary reproduction steps, environment details, and checklists when opening issues and PRs.",
            recommendation="Add issue templates in .github/ISSUE_TEMPLATE/ and a pull request template in .github/PULL_REQUEST_TEMPLATE.md.",
            file_path=".github/ISSUE_TEMPLATE/",
        )
