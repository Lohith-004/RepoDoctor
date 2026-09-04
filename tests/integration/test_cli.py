"""Integration tests for the CLI interface."""

import json
from pathlib import Path
import pytest

from repodoctor.cli import main


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "repodoctor 0.1.0" in captured.out


def test_cli_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "RepoDoctor: Local-first repository health analyzer" in captured.out


def test_cli_nonexistent_path(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    missing = tmp_path / "not_there"
    exit_code = main([str(missing)])
    assert exit_code == 2
    captured = capsys.readouterr()
    assert "does not exist" in captured.err


def test_cli_file_instead_of_dir(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file_path = tmp_path / "hello.txt"
    file_path.write_text("content", encoding="utf-8")
    exit_code = main([str(file_path)])
    assert exit_code == 2
    captured = capsys.readouterr()
    assert "not a directory" in captured.err


def test_cli_fail_under(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Empty repo will score low
    exit_code_high_threshold = main([str(tmp_path), "--fail-under", "90"])
    assert exit_code_high_threshold == 1
    captured = capsys.readouterr()
    assert "below the required threshold" in captured.err

    # Very low threshold should pass
    exit_code_low_threshold = main([str(tmp_path), "--fail-under", "0"])
    assert exit_code_low_threshold == 0


def test_cli_json_format(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main([str(tmp_path), "--format", "json"])
    assert exit_code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "overall_score" in data
    assert "summary" in data


def test_cli_output_to_file(tmp_path: Path) -> None:
    out_file = tmp_path / "reports" / "health.md"
    exit_code = main([str(tmp_path), "--format", "markdown", "-o", str(out_file)])
    assert exit_code == 0
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "# RepoDoctor Repository Health Report" in content


def test_python_m_repodoctor_execution() -> None:
    import subprocess
    import sys

    res = subprocess.run([sys.executable, "-m", "repodoctor", "--version"], capture_output=True, text=True)
    assert res.returncode == 0
    assert "repodoctor 0.1.0" in res.stdout


def test_cli_json_dynamic_version(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from repodoctor import __version__

    exit_code = main([str(tmp_path), "--format", "json"])
    assert exit_code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["repodoctor_version"] == __version__
