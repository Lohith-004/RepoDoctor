"""Unit tests for hygiene rules."""

from pathlib import Path
import pytest

from repodoctor.context import RepositoryContext
from repodoctor.rules.hygiene import (
    BuildArtifactsRule,
    TemporaryFilesRule,
)


def test_temporary_files_rule(tmp_path: Path) -> None:
    rule = TemporaryFilesRule()

    # Clean repo -> pass
    ctx_clean = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_clean).is_passed

    # Stray .DS_Store file -> fail
    (tmp_path / ".DS_Store").write_bytes(b"\x00\x01")
    ctx_dirty = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx_dirty)
    assert res.is_failed
    assert "temporary" in res.findings[0].message.lower()


def test_build_artifacts_rule(tmp_path: Path) -> None:
    rule = BuildArtifactsRule()

    # Clean repo -> pass
    ctx_clean = RepositoryContext(tmp_path)
    assert rule.evaluate(ctx_clean).is_passed

    # Committed .pyc bytecode file -> fail
    (tmp_path / "app.pyc").write_bytes(b"\x00")
    ctx_compiled = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx_compiled)
    assert res.is_failed
    assert "compiled" in res.findings[0].message.lower()


@pytest.mark.parametrize(
    "artifact_name",
    [
        "app.pyc",
        "app.pyo",
        "extension.pyd",
        "Main.class",
        "libnative.so",
        "libnative.dylib",
        "module.o",
        "module.obj",
        "app.exe",
        "library.dll",
        # Case variations
        "app.EXE",
        "library.DLL",
        "app.Pyc",
        "extension.PYD",
        "Main.CLASS",
        "libnative.SO",
        "libnative.DYLIB",
        "module.O",
        "module.OBJ",
    ],
)
def test_build_artifacts_rule_detects_all_required_patterns(tmp_path: Path, artifact_name: str) -> None:
    rule = BuildArtifactsRule()
    artifact_file = tmp_path / artifact_name
    artifact_file.write_bytes(b"\x00\x01\x02\x03")

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)

    assert res.is_failed
    assert len(res.findings) == 1
    finding = res.findings[0]
    assert finding.rule_id == "HYG002"
    assert finding.severity.name == "MEDIUM"
    assert artifact_name in finding.message
    assert finding.file_path == artifact_name


def test_build_artifacts_rule_unrelated_files_preserved(tmp_path: Path) -> None:
    rule = BuildArtifactsRule()
    (tmp_path / "README.md").write_text("# Documentation", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / "config.json").write_text("{}", encoding="utf-8")
    (tmp_path / "dataset.csv").write_text("a,b\n1,2", encoding="utf-8")
    (tmp_path / "styles.css").write_text("body { color: red; }", encoding="utf-8")

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.findings) == 0
    assert "No compiled binaries" in res.passed[0].message


def test_build_artifacts_rule_bin_file_not_flagged(tmp_path: Path) -> None:
    """Verify generic .bin files are not automatically treated as build artifacts."""
    rule = BuildArtifactsRule()
    (tmp_path / "firmware.bin").write_bytes(b"\x00" * 16)
    (tmp_path / "weights.bin").write_bytes(b"\x01" * 16)

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_passed
    assert len(res.findings) == 0


def test_build_artifacts_rule_app_exe_reproduction(tmp_path: Path) -> None:
    """Reproduction test: app.exe in a test repository must be flagged by HYG002."""
    rule = BuildArtifactsRule()
    (tmp_path / "app.exe").write_bytes(b"fake binary content")
    (tmp_path / "README.md").write_text("# Test Repo", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / ".env.example").write_text("KEY=value", encoding="utf-8")

    ctx = RepositoryContext(tmp_path)
    res = rule.evaluate(ctx)
    assert res.is_failed
    assert len(res.findings) == 1
    assert res.findings[0].rule_id == "HYG002"
    assert "app.exe" in res.findings[0].message
