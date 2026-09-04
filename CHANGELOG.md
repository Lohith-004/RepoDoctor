# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- Multi-language support (JavaScript/TypeScript, Go, Rust).
- Docker and containerfile health inspections.
- SARIF format output for GitHub Code Scanning integration.

---

## [0.1.0] - 2026-09-03

### Added
- **Core Architecture**: Local-first repository scanner engine operating offline with zero runtime dependencies on Python 3.11+.
- **Untrusted Filesystem Context**: Safe traversal with depth bounds, symlink breakout protection, and file read size limits.
- **Modular Health Rules Engine**: Extensible `HealthRule` base abstraction with built-in check suite:
  - **Documentation**: `DOC001` (README exists), `DOC002` (README content substance), `DOC003` (installation/usage guidance).
  - **Open Source**: `OSS001` (LICENSE), `OSS002` (CONTRIBUTING), `OSS003` (CODE_OF_CONDUCT), `OSS004` (SECURITY), `OSS005` (CHANGELOG).
  - **Testing**: `TST001` (tests directory), `TST002` (test files), `TST003` (test runner configuration).
  - **Project Structure**: `PRJ001` (.gitignore), `PRJ002` (pyproject.toml), `PRJ003` (package layout).
  - **GitHub Automation**: `GH001` (.github directory), `GH002` (CI/CD workflows), `GH003` (workflow structure), `GH004` (issue/PR templates).
  - **Security**: `SEC001` (untracked secrets/credentials), `SEC002` (.gitignore secret rules), `SEC003` (static security notice).
  - **Hygiene**: `HYG001` (temporary files), `HYG002` (build/compiled artifacts).
- **Transparent Scoring**: Deterministic 0–100 health scoring engine with weighted category breakdown and documented penalty deductions.
- **Reporting System**:
  - `TerminalReporter` with ANSI styling, automatic TTY detection, `NO_COLOR` support, and accessible text badges.
  - `JsonReporter` with structured, machine-readable output.
  - `MarkdownReporter` with tables, summary metrics, and collapsible passed check details for CI comments.
- **CLI Interface**: Full-featured CLI with `--fail-under`, `--format`, `--output`, `--no-color`, `--verbose`, and `--debug`.
- **Configuration**: Support for `repodoctor.toml` and `pyproject.toml [tool.repodoctor]` configuration.
- **Community Standards**: Comprehensive README, CONTRIBUTING guide, Code of Conduct, Security Policy, issue templates, and PR template.
