"""Testing health checks: tests directory, test files, and test configuration."""

from __future__ import annotations

import re
from pathlib import Path

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


TEST_DIR_CANDIDATES = [
    "tests",
    "test",
]

TEST_FILE_PATTERNS = [
    "test_*.py",
    "*_test.py",
    "*.spec.ts",
    "*.test.ts",
    "*.spec.js",
    "*.test.js",
    "*_test.go",
    "test_*.rs",
]

TEST_CONFIG_FILES = [
    "pytest.ini",
    ".pytest.ini",
    "tox.ini",
    ".coveragerc",
    "jest.config.js",
    "jest.config.ts",
]


class TestsDirectoryRule(HealthRule):
    """Checks whether a dedicated tests directory exists."""

    rule_id = "TST001"
    category = Category.TESTING
    severity = Severity.HIGH
    title = "Tests directory exists"
    description = "Checks that a dedicated tests/ or test/ directory exists."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        for candidate in TEST_DIR_CANDIDATES:
            if ctx.dir_exists(candidate):
                return self.pass_result(f"Tests directory detected ('{candidate}/').")

        return self.fail_result(
            message="No dedicated tests directory ('tests/' or 'test/') was found.",
            explanation="A standard tests directory organizes unit and integration tests and enables standard test runners.",
            recommendation="Create a 'tests/' directory at the root of the repository.",
            file_path="tests/",
        )


class TestFilesRule(HealthRule):
    """Checks whether automated test files exist."""

    rule_id = "TST002"
    category = Category.TESTING
    severity = Severity.HIGH
    title = "Test files exist"
    description = "Checks that automated test files (e.g. test_*.py) are present."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        found_test_files: list[str] = []
        for pattern in TEST_FILE_PATTERNS:
            found_test_files.extend(ctx.find_files(pattern))

        # Deduplicate
        unique_test_files = sorted(set(found_test_files))
        if unique_test_files:
            sample = ", ".join(Path(f).name for f in unique_test_files[:3])
            more = f" and {len(unique_test_files) - 3} more" if len(unique_test_files) > 3 else ""
            return self.pass_result(f"Found {len(unique_test_files)} test file(s) ({sample}{more}).")

        return self.fail_result(
            message="No automated test files were detected.",
            explanation="Automated tests are critical to verify correctness and prevent regression bugs during ongoing development.",
            recommendation="Write automated unit and integration tests (e.g., tests/test_*.py) for project functionality.",
        )


class TestConfigurationRule(HealthRule):
    """Checks whether test runner configuration is defined."""

    rule_id = "TST003"
    category = Category.TESTING
    severity = Severity.LOW
    title = "Test configuration exists"
    description = "Checks for test runner configuration (pytest, tox, jest, etc.)."

    def applies_to(self, ctx: RepositoryContext) -> bool:
        # Check if project has tests or python traits
        return ctx.is_python or ctx.dir_exists("tests")

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        # Check standalone config files
        config_file = ctx.find_first_matching(TEST_CONFIG_FILES)
        if config_file:
            return self.pass_result(f"Test configuration file detected ({config_file}).")

        # Check pyproject.toml for tool.pytest
        pyproject_content = ctx.read_text_safe("pyproject.toml")
        if pyproject_content and ("[tool.pytest" in pyproject_content or "[tool.coverage" in pyproject_content):
            return self.pass_result("Test configuration detected in pyproject.toml.")

        # Check setup.cfg for pytest
        setup_cfg = ctx.read_text_safe("setup.cfg")
        if setup_cfg and "[tool:pytest]" in setup_cfg:
            return self.pass_result("Test configuration detected in setup.cfg.")

        return self.fail_result(
            message="No test runner configuration detected (pytest, tox, etc.).",
            explanation="Explicit test runner configuration standardizes test discovery, markers, and coverage reporting across environments.",
            recommendation="Add a [tool.pytest.ini_options] section to pyproject.toml or provide a pytest.ini file.",
            file_path="pyproject.toml",
        )
