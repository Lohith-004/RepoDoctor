# RepoDoctor 🩺

> A local-first, offline-capable repository health analyzer that diagnoses project structure, documentation, security hygiene, and open-source readiness.

---

## Overview

Software repositories accumulate entropy over time. Missing contribution guidelines, incomplete documentation, accidental credential commits, missing CI workflows, or neglected test suites make codebases difficult to maintain, navigate, and contribute to.

**RepoDoctor** inspects a repository directory and produces an actionable health report with deterministic scoring (0–100) and transparent recommendations.

### Core Principles

- **Local-First & Offline**: Operates completely offline. No GitHub API tokens, cloud services, or external network requests required.
- **Safe by Design**: Treats target repositories as untrusted input. Never executes target code, never imports foreign modules, and strictly bounds file traversal depth and read sizes.
- **Deterministic & Explainable**: Computes transparent category scores based on documented penalty deductions.
- **Zero Runtime Dependencies**: Built entirely on the Python 3.11+ standard library (`tomllib`, `argparse`, `dataclasses`, `pathlib`). Installs instantaneously with zero package dependency conflicts.
- **Fast**: Employs an indexed metadata-first traversal that prunes heavy directories (`.git`, `venv`, `node_modules`) and only reads relevant files.
- **Developer Experience**: Intuitive CLI output with ANSI styling, automatic terminal detection, accessibility-first text labels, and machine-readable JSON and Markdown outputs.

---

## Installation

### Requirements
- Python 3.11 or higher

### Install via pip
```bash
pip install repodoctor
```

### Install in editable development mode
```bash
git clone <repository-url>
cd repodoctor
pip install -e .
```

---

## Quick Start

Analyze the current directory:
```bash
repodoctor .
```

Analyze a specific repository path:
```bash
repodoctor /path/to/project
```

Enforce a minimum health score threshold in CI/CD (exits with code 1 if score < 80):
```bash
repodoctor . --fail-under 80
```

Generate a Markdown report for a GitHub pull request or CI job summary:
```bash
repodoctor . --format markdown -o report.md
```

Export structured JSON for automation or dashboarding:
```bash
repodoctor . --format json -o health.json
```

---

## Example CLI Output

```text
RepoDoctor v0.1.0 - Repository Health Analyzer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 Overall Health Score:  88 / 100  [###########----]
──────────────────────────────────────────────────────
 Category Health Breakdown:
   Documentation          95/100  [###########-]
   Testing                80/100  [#########---]
   Security              100/100  [############]
   Project Structure      90/100  [###########-]
   Open Source            80/100  [#########---]
   GitHub Automation      85/100  [##########--]
   Repository Hygiene    100/100  [############]
──────────────────────────────────────────────────────
 Summary: 14 passed, 0 critical, 1 high, 2 medium, 1 low/info
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Findings (4 issues to address):

[HIGH] [TST002] Test files exist
  Issue:  No automated test files were detected.
  Why it matters: Automated tests are critical to verify correctness and prevent regression bugs during ongoing development.
  Action:         Write automated unit and integration tests (e.g., tests/test_*.py) for project functionality.

[MEDIUM] [OSS004] Security policy exists
  Target: SECURITY.md
  Issue:  No SECURITY.md policy was found.
  Why it matters: A security policy provides researchers and users a confidential channel to report potential vulnerabilities.
  Action:         Create a SECURITY.md file explaining how to report vulnerabilities privately.

(14 check(s) passed. Run with --verbose to display details.)
```

---

## Health Checks & Rules

RepoDoctor organizes rules into modular categories. Each rule assigns a stable rule ID, severity, explanation, and actionable remediation:

| Category | Rule ID | Title | Severity | Description |
| :--- | :--- | :--- | :---: | :--- |
| **Documentation** | `DOC001` | README exists | `HIGH` | Checks for `README.md`, `README.rst`, or `README.txt` |
| | `DOC002` | Substantive README | `MEDIUM` | Verifies README is not a one-line placeholder (< 100 chars) |
| | `DOC003` | Usage guidance | `LOW` | Checks for installation or getting started instructions |
| **Open Source** | `OSS001` | LICENSE file | `HIGH` | Verifies presence of an open-source license file |
| | `OSS002` | Contributing guide | `LOW` | Checks for `CONTRIBUTING.md` |
| | `OSS003` | Code of Conduct | `LOW` | Checks for `CODE_OF_CONDUCT.md` |
| | `OSS004` | Security policy | `MEDIUM` | Checks for `SECURITY.md` vulnerability reporting instructions |
| | `OSS005` | Changelog | `LOW` | Checks for `CHANGELOG.md` release notes |
| **Testing** | `TST001` | Tests directory | `HIGH` | Checks for dedicated `tests/` or `test/` directory |
| | `TST002` | Test files | `HIGH` | Detects automated test files (`test_*.py`, `*.spec.ts`, etc.) |
| | `TST003` | Test configuration | `LOW` | Detects test runner config (`pytest.ini`, `pyproject.toml`) |
| **Project Structure** | `PRJ001` | `.gitignore` exists | `MEDIUM` | Verifies non-empty `.gitignore` is present |
| | `PRJ002` | `pyproject.toml` | `MEDIUM` | Checks for modern `pyproject.toml` in Python projects |
| | `PRJ003` | Clean package layout | `LOW` | Checks for recommended `src/` layout or package folder |
| **GitHub Automation** | `GH001` | `.github` folder | `INFO` | Checks for `.github` configuration folder |
| | `GH002` | CI/CD workflow | `HIGH` | Checks for GitHub Actions workflows in `.github/workflows/` |
| | `GH003` | Valid workflow syntax | `MEDIUM` | Verifies workflows have `on:` triggers and `jobs:` |
| | `GH004` | Issue/PR templates | `LOW` | Checks for issue and pull request templates |
| **Security** | `SEC001` | No secret files detected | `CRITICAL` | Detects `.env`, private keys (`*.pem`), and credentials |
| | `SEC002` | Gitignore secret rules | `MEDIUM` | Verifies `.gitignore` explicitly ignores `.env` |
| | `SEC003` | Static security notice | `INFO` | Clarifies boundaries of static repository inspection |
| **Hygiene** | `HYG001` | Temporary files | `LOW` | Checks for committed `.DS_Store`, `Thumbs.db`, `*.tmp`, `*~` |
| | `HYG002` | No build artifacts | `MEDIUM` | Checks for compiled bytecode (`*.pyc`) and binaries (`*.exe`, `*.dll`, `*.so`) |

---

## Scoring Methodology

RepoDoctor uses a deterministic, explainable scoring engine:

1. **Category Base**: Each category begins with a perfect score of **100**.
2. **Deductions**: Discovered findings apply fixed point penalties to their respective category:
   - `CRITICAL`: **-30** points
   - `HIGH`: **-20** points
   - `MEDIUM`: **-10** points
   - `LOW`: **-5** points
   - `INFO`: **0** points (informational observation only)
   
   $$\text{Category Score} = \max(0, 100 - \sum \text{penalties})$$

3. **Overall Weighted Score**:
   Category scores are combined into an overall score ($0-100$) using standard engineering quality weights:
   - Security: **20%**
   - Testing: **20%**
   - Documentation: **15%**
   - Open Source: **15%**
   - Project Structure: **15%**
   - GitHub Automation: **10%**
   - Repository Hygiene: **5%**

---

## CLI Reference

```text
usage: repodoctor [-h] [-f {terminal,json,markdown}] [--fail-under SCORE]
                  [-o FILE] [-c FILE] [--no-color] [-v] [-q] [--debug]
                  [--version]
                  [path]

positional arguments:
  path                  Path to repository directory (default: current directory).

options:
  -h, --help            Show this help message and exit.
  -f, --format FORMAT   Report format: terminal, json, markdown.
  --fail-under SCORE    Minimum score (0-100) required; exits with 1 if failed.
  -o, --output FILE     Write report to file instead of stdout.
  -c, --config FILE     Path to custom configuration file.
  --no-color            Disable ANSI color output.
  -v, --verbose         Display verbose details, including passed checks.
  -q, --quiet           Suppress non-essential messages.
  --debug               Display full Python tracebacks upon internal errors.
  --version             Show RepoDoctor version and exit.
```

### Exit Codes
- `0`: Analysis completed successfully and score satisfies `--fail-under` (if provided).
- `1`: Analysis completed, but overall health score is below `--fail-under` threshold.
- `2`: User error (invalid arguments, path does not exist, not a directory).
- `3`: Internal application error.

---

## Configuration

RepoDoctor works with zero configuration. You can customize behavior using `repodoctor.toml` in your repository root, or the `[tool.repodoctor]` table in `pyproject.toml`:

```toml
[tool.repodoctor]
# Minimum required health score for CI checks
fail_under = 80

# Ignore specific rule IDs if not applicable to your workflow
ignore_rules = ["HYG002"]

# Additional directories to ignore during indexing
ignored_dirs = ["legacy_archive", "vendor"]

# Default output format
format = "terminal"
```

---

## CI/CD Integration

### GitHub Actions Example

Add this step to your `.github/workflows/ci.yml`:

```yaml
name: Repository Health

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  repodoctor:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install RepoDoctor
        run: pip install repodoctor

      - name: Check Repository Health
        run: repodoctor . --fail-under 80

      - name: Generate PR Summary
        if: always()
        run: repodoctor . --format markdown -o $GITHUB_STEP_SUMMARY
```

---

## Contributing & Development

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for our setup instructions and guide on writing new health rules.

### Local Development Setup
```bash
# Clone the repository
git clone <repository-url>
cd repodoctor

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Run test suite
pytest

# Run RepoDoctor on itself
repodoctor .
```

---

## Limitations

- **Static Analysis Scope**: Heuristic pattern detection cannot guarantee the absolute absence of committed secrets. Use dedicated git-history scanning tools (e.g., `gitleaks`) for comprehensive credential auditing.
- **Language Focus**: While core structure, open-source, and security rules apply to all repositories, language-specific inspections currently target Python ecosystems (`pyproject.toml`, `pytest`). Multi-language support (JavaScript, Go, Rust) is planned.

---

## License

RepoDoctor is released under the [MIT License](LICENSE).
