# RepoDoctor Health Rules Reference

This document provides a detailed specification for all built-in RepoDoctor health checks.

---

## Documentation

### `DOC001` - README File Exists
- **Category:** Documentation
- **Severity:** `HIGH` (Penalty: 20)
- **Applies To:** All repositories
- **Checked Files:** `README.md`, `README.rst`, `README.txt`, `README`
- **Rationale:** The README is the primary entry point for any developer or user discovering a project.
- **Remediation:** Create a `README.md` file in the repository root.

### `DOC002` - README Has Substantive Content
- **Category:** Documentation
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** All repositories with a README
- **Condition:** README text must be at least 100 characters in length.
- **Rationale:** One-line placeholder READMEs do not provide enough context for users or contributors.
- **Remediation:** Expand your README with project description, prerequisites, and features.

### `DOC003` - README Contains Usage Guidance
- **Category:** Documentation
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** All repositories with a README
- **Condition:** README contains terms such as "install", "installation", "getting started", "usage", "setup", or "quickstart".
- **Rationale:** Developers need actionable guidance on how to run or consume the software.
- **Remediation:** Add an 'Installation' or 'Usage' section to your README.

---

## Open Source

### `OSS001` - License File Exists
- **Category:** Open Source
- **Severity:** `HIGH` (Penalty: 20)
- **Applies To:** All repositories
- **Checked Files:** `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `COPYING`
- **Rationale:** Without an explicit open-source license, default copyright law applies and others cannot legally fork, contribute to, or use your code.
- **Remediation:** Add a standard open-source license (such as MIT or Apache 2.0) in a `LICENSE` file.

### `OSS002` - Contribution Guide Exists
- **Category:** Open Source
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** All repositories
- **Checked Files:** `CONTRIBUTING.md`, `.github/CONTRIBUTING.md`, `docs/CONTRIBUTING.md`
- **Rationale:** Sets standard procedures for local environment setup, running tests, and opening PRs.
- **Remediation:** Create a `CONTRIBUTING.md` file.

### `OSS003` - Code of Conduct Exists
- **Category:** Open Source
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** All repositories
- **Checked Files:** `CODE_OF_CONDUCT.md`, `.github/CODE_OF_CONDUCT.md`
- **Rationale:** Fosters an inclusive, respectful open-source community with clear moderation standards.
- **Remediation:** Adopt the Contributor Covenant in `CODE_OF_CONDUCT.md`.

### `OSS004` - Security Policy Exists
- **Category:** Open Source
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** All repositories
- **Checked Files:** `SECURITY.md`, `.github/SECURITY.md`
- **Rationale:** Provides security researchers with a confidential channel for responsible vulnerability disclosure.
- **Remediation:** Create a `SECURITY.md` file detailing reporting contact and response policy.

### `OSS005` - Changelog Exists
- **Category:** Open Source
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** All repositories
- **Checked Files:** `CHANGELOG.md`, `CHANGES.md`, `HISTORY.md`
- **Rationale:** Enables users to track new features, bug fixes, and breaking changes across versions.
- **Remediation:** Maintain a `CHANGELOG.md` following the Keep a Changelog standard.

---

## Testing

### `TST001` - Tests Directory Exists
- **Category:** Testing
- **Severity:** `HIGH` (Penalty: 20)
- **Applies To:** All repositories
- **Checked Folders:** `tests/`, `test/`
- **Rationale:** A dedicated directory organizes unit and integration tests and enables standard test runners.
- **Remediation:** Create a `tests/` directory.

### `TST002` - Automated Test Files Exist
- **Category:** Testing
- **Severity:** `HIGH` (Penalty: 20)
- **Applies To:** All repositories
- **Patterns:** `test_*.py`, `*_test.py`, `*.spec.ts`, `*.test.js`, etc.
- **Rationale:** Automated test suites verify correctness and prevent regression bugs.
- **Remediation:** Add automated tests covering key features.

### `TST003` - Test Configuration Exists
- **Category:** Testing
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** Python repositories or repositories with tests
- **Checked Files:** `pytest.ini`, `setup.cfg [tool:pytest]`, `pyproject.toml [tool.pytest]`
- **Rationale:** Standard configuration enables consistent test execution across local and CI environments.
- **Remediation:** Configure pytest in `pyproject.toml` or `pytest.ini`.

---

## Project Structure

### `PRJ001` - `.gitignore` Exists
- **Category:** Project Structure
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** All repositories
- **Condition:** Non-empty `.gitignore` file.
- **Rationale:** Prevents accidental commits of temporary files, build outputs, and credentials.
- **Remediation:** Add a `.gitignore` tailored for your technology stack.

### `PRJ002` - `pyproject.toml` Exists
- **Category:** Project Structure
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** Python projects
- **Condition:** Presence of `pyproject.toml`.
- **Rationale:** PEP 518/621 standard for modern Python packaging and build definitions.
- **Remediation:** Define package configuration in `pyproject.toml`.

### `PRJ003` - Clean Package Layout
- **Category:** Project Structure
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** Python projects
- **Condition:** Presence of `src/` layout or recognized package directory.
- **Rationale:** Prevents import ambiguities and keeps source code isolated from build/test files.
- **Remediation:** Structure source files under `src/<packagename>/`.

---

## GitHub Automation

### `GH001` - `.github` Directory Exists
- **Category:** GitHub Automation
- **Severity:** `INFO` (Penalty: 0)
- **Applies To:** All repositories
- **Rationale:** `.github/` is the standard location for GitHub automation, templates, and workflows.

### `GH002` - CI/CD Workflow Exists
- **Category:** GitHub Automation
- **Severity:** `HIGH` (Penalty: 20)
- **Applies To:** All repositories
- **Checked Files:** `.github/workflows/*.yml`, `.github/workflows/*.yaml`
- **Rationale:** Continuous Integration verifies builds, linters, and tests on every push and pull request.
- **Remediation:** Add `.github/workflows/ci.yml`.

### `GH003` - Valid Workflow Syntax
- **Category:** GitHub Automation
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** Repositories with workflows
- **Condition:** Workflow files must contain valid `on:` triggers and `jobs:` declarations.
- **Rationale:** Ensures workflow files are not empty placeholders.
- **Remediation:** Ensure all workflow YAML files define `on:` and `jobs:`.

### `GH004` - Issue / PR Templates Exist
- **Category:** GitHub Automation
- **Severity:** `LOW` (Penalty: 5)
- **Applies To:** All repositories
- **Checked Paths:** `.github/ISSUE_TEMPLATE/`, `.github/PULL_REQUEST_TEMPLATE.md`
- **Rationale:** Helps contributors structure issue reports and PR descriptions.
- **Remediation:** Add issue templates and pull request templates under `.github/`.

---

## Security

### `SEC001` - No Secret Files Detected
- **Category:** Security
- **Severity:** `CRITICAL` (Penalty: 30)
- **Patterns:** `.env`, `.env.local`, `*.pem`, `*.key`, `credentials.json`, `service-account*.json`
- **Exclusions:** Safe template files (`*.example`, `*.template`, `*.sample`)
- **Rationale:** Storing secret keys or credentials in the repository exposes sensitive systems to unauthorized access.
- **Remediation:** Remove sensitive files immediately, revoke/rotate any compromised credentials, and ensure patterns like `.env` are in `.gitignore`.

### `SEC002` - `.gitignore` Covers Secret Files
- **Category:** Security
- **Severity:** `MEDIUM` (Penalty: 10)
- **Applies To:** All repositories
- **Condition:** `.gitignore` must include `.env` ignore rules.
- **Rationale:** Preemptively prevents developers from accidentally committing local environment secrets.
- **Remediation:** Add `.env` and `.env.*` to `.gitignore`.

### `SEC003` - Static Security Scope
- **Category:** Security
- **Severity:** `INFO` (Penalty: 0)
- **Rationale:** Clarifies the boundaries of heuristic static analysis.

---

## Repository Hygiene

### `HYG001` - No Stray Temporary Files
- **Category:** Hygiene
- **Severity:** `LOW` (Penalty: 5)
- **Patterns:** `.DS_Store`, `Thumbs.db`, `*.tmp`, `*.swp`, `*~`, `*.bak`
- **Rationale:** Temporary files clutter git history and introduce system-specific metadata.
- **Remediation:** Delete temporary files and add patterns to `.gitignore`.

### `HYG002` - No Build or Binary Artifacts Detected
- **Category:** Hygiene
- **Severity:** `MEDIUM` (Penalty: 10)
- **Patterns:** `*.pyc`, `*.pyo`, `*.pyd`, `*.class`, `*.so`, `*.dylib`, `*.dll`, `*.exe`, `*.o`, `*.obj`
- **Rationale:** Compiled binaries and bytecode bloat git history and can cause cache discrepancies. Standard build directories (`dist/`, `build/`) are pruned during repository indexing.
- **Remediation:** Clean build outputs, delete compiled binaries, and ignore them in `.gitignore`.
