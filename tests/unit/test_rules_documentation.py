"""Unit tests for documentation rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.documentation import (
    ReadmeContentRule,
    ReadmeExistsRule,
    ReadmeUsageRule,
)


def test_readme_exists_rule(tmp_path: Path) -> None:
    rule = ReadmeExistsRule()

    # Empty repo -> fail
    ctx_empty = RepositoryContext(tmp_path)
    res_empty = rule.evaluate(ctx_empty)
    assert res_empty.is_failed
    assert "No README" in res_empty.findings[0].message

    # Add README.md -> pass
    (tmp_path / "README.md").write_text("# Project", encoding="utf-8")
    ctx_present = RepositoryContext(tmp_path)
    res_present = rule.evaluate(ctx_present)
    assert res_present.is_passed


def test_readme_content_rule(tmp_path: Path) -> None:
    rule = ReadmeContentRule()

    # No README -> skipped (handled by DOC001)
    ctx_none = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_none).is_skipped

    # Placeholder README < 100 characters -> fail
    readme = tmp_path / "README.md"
    readme.write_text("# Title\nShort description.", encoding="utf-8")
    ctx_short = RepositoryContext(tmp_path)
    res_short = rule.evaluate(ctx_short)
    assert res_short.is_failed
    assert "brief" in res_short.findings[0].message

    # Substantive README >= 100 characters -> pass
    substantive = "# Project Title\n\n" + "This is a detailed overview of the software. " * 5
    readme.write_text(substantive, encoding="utf-8")
    ctx_good = RepositoryContext(tmp_path)
    res_good = rule.evaluate(ctx_good)
    assert res_good.is_passed


def test_readme_usage_rule(tmp_path: Path) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"

    # Without usage words
    readme.write_text("# Project\n" + "Some theoretical background. " * 10, encoding="utf-8")
    ctx_no_usage = RepositoryContext(tmp_path)
    res_no_usage = rule.evaluate(ctx_no_usage)
    assert res_no_usage.is_failed
    assert "installation or usage" in res_no_usage.findings[0].message

    # With usage instructions
    readme.write_text(
        "# Project\n" + "Some background. " * 5 + "\n## Installation\npip install package\n## Usage\nRun code.",
        encoding="utf-8",
    )
    ctx_usage = RepositoryContext(tmp_path)
    res_usage = rule.evaluate(ctx_usage)
    assert res_usage.is_passed


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_readme_usage_rule_installation_heading_only(
    tmp_path: Path, encoding: str
) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Project Title\n\nGeneral description of the project.\n\n## Installation\n\nRun pip install mypkg.\n",
        encoding=encoding,
    )
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.passed) == 1
    assert res.passed[0].rule_id == "DOC003"
    assert "matched: install, installation" in res.passed[0].message


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_readme_usage_rule_usage_heading_only(tmp_path: Path, encoding: str) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Project Title\n\nGeneral description of the project.\n\n## Usage\n\nRun python -m mypkg to start.\n",
        encoding=encoding,
    )
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.passed) == 1
    assert res.passed[0].rule_id == "DOC003"
    assert "matched: usage" in res.passed[0].message


def test_readme_usage_rule_both_installation_and_usage(tmp_path: Path) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Project Title\n\n## Installation\npip install mypkg\n\n## Usage\nmypkg --run\n",
        encoding="utf-8",
    )
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.passed) == 1
    assert res.passed[0].rule_id == "DOC003"
    assert "matched: install, installation, usage" in res.passed[0].message


@pytest.mark.parametrize(
    "heading,matched_snippet",
    [
        ("## INSTALLATION", "installation"),
        ("## USAGE", "usage"),
        ("## QuickStart", "quickstart"),
        ("## Quick Start", "quick start"),
        ("## GETTING STARTED", "getting started"),
        ("## How to Use", "how to use"),
        ("## How to Run", "how to run"),
        ("## Setup", "setup"),
    ],
)
def test_readme_usage_rule_case_variations(tmp_path: Path, heading: str, matched_snippet: str) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"
    readme.write_text(f"# Project\n\n{heading}\n\nStep by step guide.\n", encoding="utf-8")
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.passed) == 1
    assert res.passed[0].rule_id == "DOC003"
    assert matched_snippet in res.passed[0].message


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_readme_usage_rule_genuinely_lacking_guidance_fails(
    tmp_path: Path, encoding: str
) -> None:
    rule = ReadmeUsageRule()
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Abstract Theory\n\n"
        "This project presents an abstract algebraic model without concrete deployment details.\n"
        "It focuses purely on formal verification and theorem proving.\n",
        encoding=encoding,
    )
    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_failed
    assert len(res.findings) == 1
    finding = res.findings[0]
    assert finding.rule_id == "DOC003"
    assert finding.severity.name == "LOW"
    assert finding.message == "README does not appear to contain installation or usage instructions."
    assert "Add an 'Installation' or 'Usage' section" in finding.recommendation


def test_readme_usage_rule_utf16_reproduction(tmp_path: Path) -> None:
    """Regression test: verify DOC003 correctly passes for UTF-16 encoded README files."""
    rule = ReadmeUsageRule()
    readme_content = (
        "# Test Repository\n\n"
        "A small test repository used to validate RepoDoctor.\n\n"
        "## Installation\n\n"
        "Clone the repository and install the dependencies.\n\n"
        "## Usage\n\n"
        "Run the application with:\n\n"
        "python app.py\n\n"
        "## Features\n\n"
        "- Simple Python application\n"
        "- Automated testing\n"
        "- Easy local development\n"
    )

    # Write as UTF-16LE with BOM (standard Windows PowerShell redirection)
    readme = tmp_path / "README.md"
    with open(readme, "wb") as f:
        f.write(readme_content.encode("utf-16"))

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.passed) == 1
    assert res.passed[0].rule_id == "DOC003"
    assert "matched: install, installation, usage" in res.passed[0].message

    # Also verify DOC002 character count is accurate rather than byte-inflated
    content_rule = ReadmeContentRule()
    res_content = content_rule.evaluate(ctx)
    assert res_content.is_passed
    assert "279 characters" in res_content.passed[0].message
