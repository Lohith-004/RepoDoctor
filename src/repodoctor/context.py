"""Safe repository context abstraction for untrusted filesystem traversal and metadata inspection."""

from __future__ import annotations

import fnmatch
import os
from pathlib import Path
from typing import Iterable


DEFAULT_IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    ".env",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".pytest_temp",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".eggs",
    "dist",
    "build",
    ".idea",
    ".vscode",
    ".svn",
    ".hg",
}

MAX_SCAN_DEPTH = 8
MAX_INDEXED_FILES = 25_000
MAX_SAFE_READ_BYTES = 200_000  # 200 KB per file inspection limit


class RepositoryContext:
    """Safe, cached repository metadata and filesystem access context."""

    def __init__(
        self,
        root_path: Path | str,
        ignored_dirs: set[str] | None = None,
        max_depth: int = MAX_SCAN_DEPTH,
        max_files: int = MAX_INDEXED_FILES,
    ) -> None:
        self.root_path = Path(root_path).resolve()
        if not self.root_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.root_path}")
        if not self.root_path.is_dir():
            raise NotADirectoryError(f"Target path is not a directory: {self.root_path}")

        self.ignored_dirs = set(ignored_dirs) if ignored_dirs is not None else DEFAULT_IGNORED_DIRS
        self.max_depth = max_depth
        self.max_files = max_files

        # Indexed caches
        self._relative_files: list[str] = []
        self._relative_dirs: list[str] = []
        self._file_cache: dict[str, str | None] = {}
        self._scanned = False

        # Trait flags (cached)
        self._is_git: bool | None = None
        self._has_github: bool | None = None

        # Build index
        self._index_repository()

    @property
    def files(self) -> list[str]:
        """All indexed relative file paths using POSIX forward slashes."""
        return self._relative_files

    @property
    def directories(self) -> list[str]:
        """All indexed relative directory paths using POSIX forward slashes."""
        return self._relative_dirs

    @property
    def total_files_indexed(self) -> int:
        """Number of files indexed in repository."""
        return len(self._relative_files)

    @property
    def is_git(self) -> bool:
        """True if the repository root contains a .git directory."""
        if self._is_git is None:
            git_dir = self.root_path / ".git"
            self._is_git = git_dir.exists() and git_dir.is_dir()
        return self._is_git

    @property
    def has_github(self) -> bool:
        """True if the repository root contains a .github directory."""
        if self._has_github is None:
            gh_dir = self.root_path / ".github"
            self._has_github = gh_dir.exists() and gh_dir.is_dir()
        return self._has_github

    @property
    def is_python(self) -> bool:
        """Detect if the repository has Python characteristics."""
        python_indicators = [
            "pyproject.toml",
            "setup.py",
            "setup.cfg",
            "requirements.txt",
            "Pipfile",
            "tox.ini",
            "poetry.lock",
        ]
        if any(self.file_exists(ind) for ind in python_indicators):
            return True
        # Check if any .py files exist in the indexed files
        return any(f.endswith(".py") for f in self._relative_files)

    def _index_repository(self) -> None:
        """Safely index repository tree with depth limit, count limit, and symlink protection."""
        if self._scanned:
            return

        visited_real_paths: set[Path] = set()

        for dirpath, dirnames, filenames in os.walk(self.root_path, followlinks=False):
            current_dir = Path(dirpath)

            # Prevent circular or duplicate traversals
            try:
                real_dir = current_dir.resolve()
            except OSError:
                continue

            if real_dir in visited_real_paths:
                dirnames.clear()
                continue
            visited_real_paths.add(real_dir)

            # Calculate relative path from repository root
            try:
                rel_dir = current_dir.relative_to(self.root_path)
            except ValueError:
                # Path is outside repo root
                dirnames.clear()
                continue

            # Check depth limit
            depth = len(rel_dir.parts)
            if depth > self.max_depth:
                dirnames.clear()
                continue

            # Prune ignored directories in-place
            dirnames[:] = [
                d for d in dirnames
                if d not in self.ignored_dirs and d != ".git"
            ]

            # Record relative directory
            if rel_dir.parts:
                self._relative_dirs.append(rel_dir.as_posix())

            # Record files
            for filename in filenames:
                file_path = current_dir / filename

                # Check symlink safety: don't index symlinks pointing outside the repository
                if file_path.is_symlink():
                    try:
                        resolved = file_path.resolve()
                        if not resolved.is_relative_to(self.root_path):
                            continue
                    except (OSError, ValueError):
                        continue

                rel_file = (rel_dir / filename).as_posix()
                self._relative_files.append(rel_file)

                if len(self._relative_files) >= self.max_files:
                    # Guardrail: stop indexing if max file count reached
                    self._scanned = True
                    return

        self._scanned = True

    def file_exists(self, rel_path: str) -> bool:
        """Check if a file exists at the given relative path."""
        normalized = Path(os.path.normpath(rel_path)).as_posix()
        return normalized in self._relative_files

    def dir_exists(self, rel_path: str) -> bool:
        """Check if a directory exists at the given relative path."""
        norm_str = os.path.normpath(rel_path)
        normalized = Path(norm_str).as_posix()
        if not normalized or normalized == ".":
            return True
        if normalized in self._relative_dirs:
            return True
        target = self.root_path / norm_str
        try:
            resolved = target.resolve()
            if not resolved.is_relative_to(self.root_path):
                return False
            return resolved.is_dir()
        except (OSError, ValueError):
            return False

    def find_first_matching(self, candidates: Iterable[str]) -> str | None:
        """Return the first candidate relative path that exists (case-sensitive then insensitive)."""
        candidate_list = list(candidates)
        # Direct check
        for candidate in candidate_list:
            if self.file_exists(candidate):
                return candidate

        # Case-insensitive check
        lower_candidates = {c.lower(): c for c in candidate_list}
        for rel_file in self._relative_files:
            base_name = Path(rel_file).name.lower()
            if base_name in lower_candidates:
                return rel_file

        return None

    def find_files(self, pattern: str) -> list[str]:
        """Find relative file paths matching a glob pattern (e.g. 'tests/test_*.py' or '*.py')."""
        matches: list[str] = []
        for rel_path in self._relative_files:
            if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(Path(rel_path).name, pattern):
                matches.append(rel_path)
        return sorted(matches)

    def list_files_in_dir(self, rel_dir: str) -> list[str]:
        """List all indexed relative files directly or transitively within a directory."""
        normalized = Path(os.path.normpath(rel_dir)).as_posix()
        prefix = f"{normalized}/" if normalized and normalized != "." else ""
        return [f for f in self._relative_files if f.startswith(prefix)]

    def get_file_size(self, rel_path: str) -> int | None:
        """Get file size in bytes safely, returning None if inaccessible or outside repository."""
        target = self.root_path / os.path.normpath(rel_path)
        try:
            resolved = target.resolve()
            if not resolved.is_relative_to(self.root_path):
                return None
            return target.stat().st_size
        except (OSError, ValueError):
            return None

    def read_text_safe(self, rel_path: str, max_bytes: int = MAX_SAFE_READ_BYTES) -> str | None:
        """Safely read text content of a file up to max_bytes with encoding fallback and error handling."""
        normalized = Path(rel_path).as_posix()
        if normalized in self._file_cache:
            return self._file_cache[normalized]

        target = self.root_path / rel_path
        try:
            # Check symlink boundary safety
            resolved = target.resolve()
            if not resolved.is_relative_to(self.root_path):
                return None

            if not target.is_file():
                return None

            size = target.stat().st_size
            bytes_to_read = min(size, max_bytes)

            with open(target, "rb") as f:
                raw_bytes = f.read(bytes_to_read)

            if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
                try:
                    content = raw_bytes.decode("utf-16")
                except UnicodeDecodeError:
                    content = raw_bytes.decode("utf-16", errors="replace")
            elif len(raw_bytes) >= 4 and (
                raw_bytes[1] == 0 and raw_bytes[3] == 0 and raw_bytes[0] != 0 and raw_bytes[2] != 0
            ):
                try:
                    content = raw_bytes.decode("utf-16-le")
                except UnicodeDecodeError:
                    content = raw_bytes.decode("latin-1", errors="replace")
            elif len(raw_bytes) >= 4 and (
                raw_bytes[0] == 0 and raw_bytes[2] == 0 and raw_bytes[1] != 0 and raw_bytes[3] != 0
            ):
                try:
                    content = raw_bytes.decode("utf-16-be")
                except UnicodeDecodeError:
                    content = raw_bytes.decode("latin-1", errors="replace")
            else:
                try:
                    content = raw_bytes.decode("utf-8-sig")
                except UnicodeDecodeError:
                    content = raw_bytes.decode("latin-1", errors="replace")

            self._file_cache[normalized] = content
            return content
        except OSError:
            return None
