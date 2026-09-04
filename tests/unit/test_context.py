"""Unit tests for safe repository context."""

import os
from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext


def test_context_path_validation(tmp_path: Path) -> None:
    non_existent = tmp_path / "does_not_exist"
    with pytest.raises(FileNotFoundError):
        RepositoryContext(non_existent)

    file_path = tmp_path / "file.txt"
    file_path.write_text("hello", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        RepositoryContext(file_path)


def test_context_indexing_and_ignored_dirs(tmp_path: Path) -> None:
    # Root files
    (tmp_path / "README.md").write_text("# Project", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')", encoding="utf-8")

    # Ignored directories
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("git config", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "pkg.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "pyvenv.cfg").write_text("home=...", encoding="utf-8")

    ctx = RepositoryContext(tmp_path)

    # Check files indexed
    assert "README.md" in ctx.files
    assert "src/main.py" in ctx.files

    # Check ignored directories are pruned
    assert not any(f.startswith(".git/") for f in ctx.files)
    assert not any(f.startswith("node_modules/") for f in ctx.files)
    assert not any(f.startswith(".venv/") for f in ctx.files)


def test_context_traits(tmp_path: Path) -> None:
    # Initially not git, not python
    ctx = RepositoryContext(tmp_path)
    assert not ctx.is_git
    assert not ctx.has_github
    assert not ctx.is_python

    # Add python file and git dir
    (tmp_path / ".git").mkdir()
    (tmp_path / ".github").mkdir()
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'", encoding="utf-8")

    ctx2 = RepositoryContext(tmp_path)
    assert ctx2.is_git
    assert ctx2.has_github
    assert ctx2.is_python


def test_context_safe_reading_and_fallbacks(tmp_path: Path) -> None:
    # Standard UTF-8 file
    utf8_file = tmp_path / "utf8.txt"
    utf8_file.write_text("Standard UTF-8 text", encoding="utf-8")

    # Latin-1 / non-UTF8 binary file
    latin1_file = tmp_path / "latin1.txt"
    with open(latin1_file, "wb") as f:
        f.write(b"Hello \xe9\xe8\xe0 world")  # invalid utf-8 bytes

    # Large file
    large_file = tmp_path / "large.txt"
    large_file.write_bytes(b"A" * 50_000)

    ctx = RepositoryContext(tmp_path)

    # Normal read
    text = ctx.read_text_safe("utf8.txt")
    assert text == "Standard UTF-8 text"

    # Latin-1 fallback read
    l_text = ctx.read_text_safe("latin1.txt")
    assert l_text is not None
    assert "Hello" in l_text

    # Max bytes bounded read
    bounded_text = ctx.read_text_safe("large.txt", max_bytes=100)
    assert bounded_text is not None
    assert len(bounded_text) == 100

    # Nonexistent file read safely returns None
    assert ctx.read_text_safe("missing.txt") is None


def test_context_encoding_support(tmp_path: Path) -> None:
    # UTF-8 with BOM
    utf8_bom = tmp_path / "utf8_bom.txt"
    with open(utf8_bom, "wb") as f:
        f.write(b"\xef\xbb\xbf# UTF-8 with BOM")

    # UTF-16LE with BOM
    utf16_le = tmp_path / "utf16_le.txt"
    with open(utf16_le, "wb") as f:
        f.write("# UTF-16 LE text".encode("utf-16"))

    # UTF-16BE with BOM
    utf16_be = tmp_path / "utf16_be.txt"
    with open(utf16_be, "wb") as f:
        f.write(b"\xfe\xff" + "# UTF-16 BE text".encode("utf-16-be"))

    # UTF-16LE without BOM
    utf16_nobom = tmp_path / "utf16_nobom.txt"
    with open(utf16_nobom, "wb") as f:
        f.write("# UTF-16 no BOM".encode("utf-16-le"))

    ctx = RepositoryContext(tmp_path)

    text_bom = ctx.read_text_safe("utf8_bom.txt")
    assert text_bom == "# UTF-8 with BOM"

    text_le = ctx.read_text_safe("utf16_le.txt")
    assert text_le == "# UTF-16 LE text"

    text_be = ctx.read_text_safe("utf16_be.txt")
    assert text_be == "# UTF-16 BE text"

    text_nobom = ctx.read_text_safe("utf16_nobom.txt")
    assert text_nobom == "# UTF-16 no BOM"


def test_context_queries(tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_one.py").write_text("def test_1(): pass", encoding="utf-8")
    (tmp_path / "tests" / "test_two.py").write_text("def test_2(): pass", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("app = True", encoding="utf-8")

    ctx = RepositoryContext(tmp_path)

    assert ctx.file_exists("tests/test_one.py")
    assert not ctx.file_exists("tests/missing.py")
    assert ctx.dir_exists("tests")

    test_files = ctx.find_files("test_*.py")
    assert len(test_files) == 2
    assert "tests/test_one.py" in test_files

    files_in_src = ctx.list_files_in_dir("src")
    assert files_in_src == ["src/app.py"]

    first_match = ctx.find_first_matching(["README.md", "src/app.py"])
    assert first_match == "src/app.py"


def test_context_max_depth(tmp_path: Path) -> None:
    # Create deep nesting: d1/d2/d3/d4/d5/d6
    deep = tmp_path
    for i in range(6):
        deep = deep / f"d{i}"
        deep.mkdir()
    (deep / "deep_file.txt").write_text("deep", encoding="utf-8")

    ctx = RepositoryContext(tmp_path, max_depth=3)
    # File at depth 6 should not be indexed
    assert not any("deep_file.txt" in f for f in ctx.files)


def test_context_path_traversal_safety(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("code = 1", encoding="utf-8")

    # Outside file and directory
    outside = tmp_path / "outside_dir"
    outside.mkdir()
    outside_file = tmp_path / "secret.txt"
    outside_file.write_text("secret content", encoding="utf-8")

    ctx = RepositoryContext(repo)

    # Path traversal breakout in dir_exists must return False
    assert not ctx.dir_exists("../outside_dir")
    assert not ctx.dir_exists("../../")

    # Normalized internal dir must succeed
    assert ctx.dir_exists("./src")
    assert ctx.dir_exists("src/../src")

    # Path traversal breakout in get_file_size must return None
    assert ctx.get_file_size("../secret.txt") is None

    # Path traversal breakout in read_text_safe must return None
    assert ctx.read_text_safe("../secret.txt") is None

    # Normalized internal file check
    assert ctx.file_exists("./src/app.py")
    assert ctx.file_exists("src/../src/app.py")
