"""Unit tests for configuration loading."""

from pathlib import Path
import pytest

from repodoctor.config import RepoDoctorConfig, load_config


def test_default_config() -> None:
    cfg = RepoDoctorConfig()
    assert cfg.fail_under is None
    assert cfg.ignore_rules == []
    assert cfg.format == "terminal"
    assert not cfg.no_color


def test_config_from_dict() -> None:
    data = {
        "fail_under": 85,
        "ignore_rules": ["DOC003", "HYG001"],
        "ignored_dirs": ["custom_dir"],
        "format": "json",
        "no_color": True,
        "verbose": True,
    }
    cfg = RepoDoctorConfig.from_dict(data)
    assert cfg.fail_under == 85
    assert cfg.ignore_rules == ["DOC003", "HYG001"]
    assert cfg.ignored_dirs == ["custom_dir"]
    assert cfg.format == "json"
    assert cfg.no_color is True
    assert cfg.verbose is True


def test_load_config_from_standalone_toml(tmp_path: Path) -> None:
    toml_file = tmp_path / "repodoctor.toml"
    toml_file.write_text(
        """
        [repodoctor]
        fail_under = 80
        ignore_rules = ["HYG002"]
        format = "markdown"
        """,
        encoding="utf-8",
    )

    cfg = load_config(tmp_path)
    assert cfg.fail_under == 80
    assert cfg.ignore_rules == ["HYG002"]
    assert cfg.format == "markdown"


def test_load_config_from_pyproject(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
        [tool.repodoctor]
        fail_under = 90
        ignore_rules = ["SEC002"]
        format = "json"
        """,
        encoding="utf-8",
    )

    cfg = load_config(tmp_path)
    assert cfg.fail_under == 90
    assert cfg.ignore_rules == ["SEC002"]
    assert cfg.format == "json"


def test_load_config_explicit_file(tmp_path: Path) -> None:
    custom = tmp_path / "custom.toml"
    custom.write_text(
        """
        fail_under = 75
        format = "terminal"
        """,
        encoding="utf-8",
    )

    cfg = load_config(tmp_path, config_file=custom)
    assert cfg.fail_under == 75


def test_load_config_malformed_toml_fallback(tmp_path: Path) -> None:
    broken = tmp_path / "repodoctor.toml"
    broken.write_text("INVALID [[[ TOML CONTENT", encoding="utf-8")

    # Should not raise exception, but return default config
    cfg = load_config(tmp_path)
    assert cfg.fail_under is None
    assert cfg.format == "terminal"
