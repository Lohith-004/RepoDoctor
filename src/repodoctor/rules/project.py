"""Project structure and Python quality rules."""

from __future__ import annotations

from pathlib import Path

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


class GitignoreRule(HealthRule):
    """Checks whether a non-empty .gitignore file is present."""

    rule_id = "PRJ001"
    category = Category.PROJECT
    severity = Severity.MEDIUM
    title = ".gitignore exists"
    description = "Checks that a .gitignore file is present and not empty."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        if not ctx.file_exists(".gitignore"):
            return self.fail_result(
                message="No .gitignore file found in repository root.",
                explanation="Without .gitignore, temporary files, build artifacts, virtual environments, and sensitive keys risk being committed to version control.",
                recommendation="Create a .gitignore file containing appropriate ignore patterns for your tech stack.",
                file_path=".gitignore",
            )

        content = ctx.read_text_safe(".gitignore")
        lines = [line.strip() for line in (content or "").splitlines() if line.strip() and not line.startswith("#")]
        if not lines:
            return self.fail_result(
                message=".gitignore file exists but is empty.",
                explanation="An empty .gitignore provides no protection against committing unintended artifacts.",
                recommendation="Populate .gitignore with patterns for temporary files, build outputs, and dependencies.",
                file_path=".gitignore",
            )

        return self.pass_result(f".gitignore file detected with {len(lines)} active pattern(s).")


class PyprojectTomlRule(HealthRule):
    """Checks whether pyproject.toml exists for Python projects."""

    rule_id = "PRJ002"
    category = Category.PROJECT
    severity = Severity.MEDIUM
    title = "pyproject.toml packaging configuration exists"
    description = "Checks that Python repositories use pyproject.toml as the modern standard packaging specification."

    def applies_to(self, ctx: RepositoryContext) -> bool:
        return ctx.is_python

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        if ctx.file_exists("pyproject.toml"):
            return self.pass_result("Standard pyproject.toml configuration detected.")

        return self.fail_result(
            message="No pyproject.toml file detected in Python repository.",
            explanation="PEP 518 and PEP 621 establish pyproject.toml as the canonical packaging and metadata specification for Python.",
            recommendation="Add a pyproject.toml configuring project metadata, dependencies, and build backend.",
            file_path="pyproject.toml",
        )


class PackageLayoutRule(HealthRule):
    """Checks whether the repository uses a clean package layout (src/ layout or organized package)."""

    rule_id = "PRJ003"
    category = Category.PROJECT
    severity = Severity.LOW
    title = "Clean package layout detected"
    description = "Checks for a standard package layout, such as the recommended src/ layout for Python."

    def applies_to(self, ctx: RepositoryContext) -> bool:
        return ctx.is_python

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        # Check for src/ layout
        if ctx.dir_exists("src"):
            src_files = ctx.list_files_in_dir("src")
            if any(f.endswith(".py") for f in src_files):
                return self.pass_result("Recommended 'src/' layout detected.")

        # Check for root package directory (e.g. dir with __init__.py that is not tests)
        root_packages: list[str] = []
        for rel_file in ctx.find_files("__init__.py"):
            parts = Path(rel_file).parts
            if len(parts) >= 2 and parts[0] not in ("tests", "test"):
                root_packages.append(parts[0])

        unique_packages = sorted(set(root_packages))
        if unique_packages:
            return self.pass_result(f"Package directory detected ('{unique_packages[0]}/').")

        return self.fail_result(
            message="No structured package layout (such as 'src/<package>' or package directory) was detected.",
            explanation="A clean package layout prevents import confusion, accidental packaging of test files, and improves codebase navigation.",
            recommendation="Adopt the 'src/' layout (e.g. src/mypackage/) for robust package isolation.",
        )
