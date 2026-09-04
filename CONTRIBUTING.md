# Contributing to RepoDoctor

Thank you for your interest in contributing to **RepoDoctor**! We are committed to building an approachable, robust, and production-grade developer tool for the open-source community.

Please take a moment to review this guide before submitting issues or pull requests.

---

## Code of Conduct

All contributors and maintainers are expected to adhere to our [Code of Conduct](CODE_OF_CONDUCT.md). Please report unacceptable behavior to `maintainers@repodoctor.org`.

---

## Development Setup

### Prerequisites
- **Python 3.11** or higher
- **git**

### Step-by-Step Setup

1. **Fork and Clone:**
   ```bash
   git clone https://github.com/<your-username>/repodoctor.git
   cd repodoctor
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment:**
   - **Linux / macOS:**
     ```bash
     source .venv/bin/activate
     ```
   - **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     ```

4. **Install Development Dependencies:**
   ```bash
   pip install -e ".[dev]"
   ```

5. **Verify Installation:**
   ```bash
   pytest
   repodoctor .
   ```

---

## Project Structure

RepoDoctor follows a modern `src/` layout:

```text
src/
  repodoctor/
    __init__.py          # Version and top-level exports
    cli.py               # Argument parsing, exit codes, CLI entry point
    context.py           # Safe repository indexing and traversal abstraction
    models.py            # Domain models (Severity, Category, Finding, ScanResult)
    scoring.py           # 0-100 deterministic scoring engine
    config.py            # TOML configuration loader (repodoctor.toml / pyproject.toml)
    scanner.py           # Orchestrates context, rules, and scoring
    rules/
      base.py            # HealthRule abstract base class & registry
      documentation.py   # README existence, substance, usage instructions
      opensource.py      # LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG
      testing.py         # Test directories, test files, test configuration
      project.py         # .gitignore, pyproject.toml, package layout
      github.py          # .github, workflows, workflow structure, templates
      security.py        # Sensitive files, .gitignore secrets coverage
      hygiene.py         # Temporary files, build artifacts
    reporting/
      base.py            # Base reporter interface
      terminal.py        # Terminal formatting with ANSI color & accessibility
      json.py            # Machine-readable JSON output
      markdown.py        # GitHub Flavored Markdown output
tests/
  unit/                  # Unit tests for models, context, scoring, and rules
  integration/           # CLI end-to-end tests and full scan tests
  fixtures/              # Mock repositories testing various conditions
```

---

## How to Add a New Health Rule

RepoDoctor is built around modular, independently testable rules. Adding a new rule is straightforward:

1. **Choose or create a category module** in `src/repodoctor/rules/`.
2. **Subclass `HealthRule`**:
   ```python
   from repodoctor.context import RepositoryContext
   from repodoctor.models import Category, Severity
   from repodoctor.rules.base import HealthRule, RuleEvaluation

   class DockerfileLintRule(HealthRule):
       rule_id = "DOCK001"
       category = Category.PROJECT
       severity = Severity.MEDIUM
       title = "Dockerfile exists"
       description = "Checks that a Dockerfile is present for containerized projects."

       def applies_to(self, ctx: RepositoryContext) -> bool:
           # Conditionally run rule if project is containerized
           return ctx.file_exists("docker-compose.yml") or ctx.file_exists("Dockerfile")

       def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
           if ctx.file_exists("Dockerfile"):
               return self.pass_result("Dockerfile detected.")
           return self.fail_result(
               message="Project references containers but no Dockerfile was found.",
               explanation="Container manifests ensure reproducible build environments.",
               recommendation="Add a Dockerfile to the root of the repository.",
               file_path="Dockerfile",
           )
   ```
3. **Register the rule** in `src/repodoctor/rules/__init__.py` within `DEFAULT_RULE_CLASSES`.
4. **Write unit tests** in `tests/unit/test_rules_*.py` verifying both pass, fail, and edge cases.
5. **Document the rule** in `README.md` and `docs/rules.md`.

---

## Running Tests

Run the complete test suite:
```bash
pytest
```

Run tests with coverage reporting:
```bash
pytest --cov=repodoctor --cov-report=term-missing
```

Run a specific test module:
```bash
pytest tests/unit/test_scoring.py
```

---

## Pull Request Process

1. **Branch Naming:** Use clear branch names like `feature/add-docker-rules` or `fix/gitignore-parsing`.
2. **Coding Standards:**
   - Adhere to PEP 8 conventions.
   - Include type annotations on all function signatures.
   - Use meaningful variable and function names.
   - Avoid adding external runtime dependencies without maintainer alignment.
3. **Tests Required:** Every change must include unit or integration tests verifying the behavior.
4. **Self-Check:** Run RepoDoctor against itself before committing:
   ```bash
   repodoctor . --fail-under 80
   ```
5. **Submit PR:** Open a Pull Request on GitHub describing what was changed and why.

---

## Reporting Issues

- **Bug Reports:** Use the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.yml). Include operating system, Python version, error messages, and reproducible steps.
- **Rule Proposals:** Use the [Rule Proposal template](.github/ISSUE_TEMPLATE/rule_proposal.yml) describing the rationale, category, default severity, and remediation guidance.
