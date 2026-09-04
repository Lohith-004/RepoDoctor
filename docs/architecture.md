# RepoDoctor Architecture

This document describes the internal software architecture, security boundaries, and data flow of **RepoDoctor**.

---

## High-Level Architecture

RepoDoctor is designed around four decoupled layers:

```text
┌────────────────────────────────────────────────────────┐
│                      CLI Layer                         │
│   (cli.py - Argument parsing, format routing, exit)    │
└───────────────┬────────────────────────┬───────────────┘
                │                        │
                ▼                        ▼
┌────────────────────────┐      ┌────────────────────────┐
│     Configuration      │      │    RepositoryContext   │
│ (repodoctor/pyproject) │      │ (Safe FS, tree, bounds)│
└───────────────┬────────┘      └────────┬───────────────┘
                │                        │
                └───────────┬────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│                    Scanner Engine                      │
│      (scanner.py - Rule discovery, orchestration)      │
└───────────────────────────┬────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌────────────────────────┐      ┌────────────────────────┐
│     Rule Registry      │      │     Scoring Engine     │
│  (Modular HealthRules) │      │ (0-100 deterministic)  │
└─────────────┬──────────┘      └────────┬───────────────┘
              │                          │
              └─────────────┬────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│                    Reporting Layer                     │
│       (Terminal, JSON, Markdown formatters)            │
└────────────────────────────────────────────────────────┘
```

---

## 1. Untrusted Input & Security Model

A foundational requirement is treating any analyzed repository as **untrusted input**.

### Key Defenses
- **No Dynamic Imports**: RepoDoctor never imports modules or executes scripts from the target repository.
- **Symlink Boundary Checking**: During file tree traversal, all symlinks are resolved and checked against the repository root using `.resolve().is_relative_to(root)`. Any symlinks pointing outside the repository boundary are strictly skipped.
- **Resource Exhaustion Guards**:
  - Max scan depth: 8 directory levels.
  - Max indexed files: 25,000 files.
  - Max file read buffer: 200 KB per file.
- **Defensive I/O**: Text reading catches `UnicodeDecodeError`, falling back to `latin-1` with error replacement, and handles `PermissionError` or broken files without crashing.

---

## 2. Repository Context (`context.py`)

Rather than having each rule perform costly directory walks, `RepositoryContext` traverses the filesystem once. It:
1. Prunes ignored directories (`.git`, `node_modules`, `venv`, `build`, etc.).
2. Caches normalized relative paths using POSIX forward slashes.
3. Computes repository traits lazily (`is_python`, `is_git`, `has_github`).
4. Provides fast, memory-safe helper methods:
   - `file_exists(rel_path)`
   - `dir_exists(rel_path)`
   - `find_first_matching(candidates)`
   - `find_files(glob_pattern)`
   - `read_text_safe(rel_path, max_bytes)`

---

## 3. Modular Rule Engine (`rules/`)

Every check subclasses `HealthRule`:

```python
class HealthRule(ABC):
    rule_id: str
    category: Category
    severity: Severity
    title: str
    description: str

    def applies_to(self, ctx: RepositoryContext) -> bool:
        ...

    @abstractmethod
    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        ...
```

Rules are self-contained and isolated. If an unexpected exception occurs inside a rule's `evaluate()` method, the `RepositoryScanner` catches it, records an informational diagnostic finding, and proceeds with the rest of the scan.

---

## 4. Scoring Engine (`scoring.py`)

The scoring model is:
- Deterministic (same inputs always produce the exact same score).
- Bounded (scores are always integers between 0 and 100).
- Transparent (calculated via simple deduction arithmetic).

### Deduction Table
| Severity | Penalty |
| :--- | :---: |
| `CRITICAL` | -30 pts |
| `HIGH` | -20 pts |
| `MEDIUM` | -10 pts |
| `LOW` | -5 pts |
| `INFO` | 0 pts |

### Category Weights
- Security: 20%
- Testing: 20%
- Documentation: 15%
- Open Source: 15%
- Project Structure: 15%
- GitHub Automation: 10%
- Repository Hygiene: 5%

$$\text{Overall Score} = \text{round}\left( \frac{\sum (\text{Category Score} \times \text{Weight})}{\sum \text{Weights}} \right)$$

---

## 5. Reporting Layer (`reporting/`)

The presentation layer is decoupled from domain logic. Each reporter implements `BaseReporter.render(result: ScanResult) -> str`:
- **`TerminalReporter`**: Interactive CLI formatting with ANSI colors, automatic `NO_COLOR` and non-TTY fallback, progress meters, and explicit textual severity indicators for accessibility.
- **`JsonReporter`**: Full serialization conforming to a stable dictionary schema.
- **`MarkdownReporter`**: Formats tables, severity badges, callout blocks, and collapsible `<details>` blocks for GitHub pull requests and CI summaries.
