"""Repository hygiene rules: temporary files and stray build artifacts."""

from __future__ import annotations

import fnmatch
from pathlib import Path

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


TEMP_PATTERNS = [
    ".DS_Store",
    "Thumbs.db",
    "desktop.ini",
    "*.tmp",
    "*.swp",
    "*.swo",
    "*~",
    "*.bak",
]

BUILD_ARTIFACT_PATTERNS = [
    "*.pyc",
    "*.pyo",
    "*.pyd",
    "*.class",
    "*.so",
    "*.dylib",
    "*.dll",
    "*.exe",
    "*.o",
    "*.obj",
]


class TemporaryFilesRule(HealthRule):
    """Checks for stray OS or editor temporary files."""

    rule_id = "HYG001"
    category = Category.HYGIENE
    severity = Severity.LOW
    title = "No stray temporary files detected"
    description = "Checks that editor swap files, OS metadata (.DS_Store, Thumbs.db), and backup files are not committed."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        found_temp_files: list[str] = []

        for rel_path in ctx.files:
            file_name = Path(rel_path).name
            if any(fnmatch.fnmatch(file_name, pat) for pat in TEMP_PATTERNS):
                found_temp_files.append(rel_path)

        if found_temp_files:
            sample = ", ".join(found_temp_files[:3])
            more = f" and {len(found_temp_files) - 3} more" if len(found_temp_files) > 3 else ""
            return self.fail_result(
                message=f"Stray temporary file(s) detected: {sample}{more}.",
                explanation="Temporary files clutter repository diffs, introduce OS-specific metadata, and should be excluded.",
                recommendation="Delete temporary files and add their patterns to .gitignore.",
                file_path=found_temp_files[0],
            )

        return self.pass_result("No temporary OS or editor files detected.")


class BuildArtifactsRule(HealthRule):
    """Checks for build artifacts and compiled files."""

    rule_id = "HYG002"
    category = Category.HYGIENE
    severity = Severity.MEDIUM
    title = "No build or binary artifacts detected"
    description = "Checks that compiled bytecode or build outputs are not present in the repository."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        found_artifacts: list[str] = []

        for rel_path in ctx.files:
            file_name = Path(rel_path).name.lower()
            if any(fnmatch.fnmatch(file_name, pat.lower()) for pat in BUILD_ARTIFACT_PATTERNS):
                found_artifacts.append(rel_path)

        if found_artifacts:
            sample = ", ".join(found_artifacts[:3])
            more = f" and {len(found_artifacts) - 3} more" if len(found_artifacts) > 3 else ""
            return self.fail_result(
                message=f"Build or compiled artifact(s) detected: {sample}{more}.",
                explanation="Compiled binaries and bytecode bloat git history and can cause mysterious cache inconsistencies across environments.",
                recommendation="Remove compiled artifacts and ensure build directories and bytecode are ignored in .gitignore.",
                file_path=found_artifacts[0],
            )

        return self.pass_result("No compiled binaries or build artifacts detected in source tree.")
