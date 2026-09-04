"""Configuration management supporting repodoctor.toml and pyproject.toml [tool.repodoctor]."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RepoDoctorConfig:
    """RepoDoctor execution configuration."""

    fail_under: int | None = None
    ignore_rules: list[str] = field(default_factory=list)
    ignored_dirs: list[str] = field(default_factory=list)
    format: str = "terminal"
    no_color: bool = False
    verbose: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RepoDoctorConfig:
        """Create configuration instance from dictionary."""
        return cls(
            fail_under=data.get("fail_under"),
            ignore_rules=list(data.get("ignore_rules", [])),
            ignored_dirs=list(data.get("ignored_dirs", [])),
            format=str(data.get("format", "terminal")),
            no_color=bool(data.get("no_color", False)),
            verbose=bool(data.get("verbose", False)),
        )


def load_config(repo_root: Path, config_file: Path | None = None) -> RepoDoctorConfig:
    """Load configuration from explicit file, repodoctor.toml, or pyproject.toml."""
    # 1. Explicit config file
    if config_file is not None:
        if config_file.is_file():
            return _parse_toml_file(config_file, section_name=None)
        return RepoDoctorConfig()

    # 2. Check repodoctor.toml in repo root
    standalone_config = repo_root / "repodoctor.toml"
    if standalone_config.is_file():
        return _parse_toml_file(standalone_config, section_name=None)

    # 3. Check pyproject.toml [tool.repodoctor]
    pyproject = repo_root / "pyproject.toml"
    if pyproject.is_file():
        return _parse_toml_file(pyproject, section_name="tool.repodoctor")

    return RepoDoctorConfig()


def _parse_toml_file(path: Path, section_name: str | None = None) -> RepoDoctorConfig:
    """Parse a TOML configuration file safely."""
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)

        if section_name:
            # Look up nested section e.g. "tool.repodoctor"
            parts = section_name.split(".")
            current = data
            for part in parts:
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return RepoDoctorConfig()
            if isinstance(current, dict):
                return RepoDoctorConfig.from_dict(current)
            return RepoDoctorConfig()

        # For standalone config, root keys or [repodoctor] section
        config_dict = data.get("repodoctor", data)
        return RepoDoctorConfig.from_dict(config_dict)
    except (OSError, tomllib.TOMLDecodeError):
        # Gracefully fall back to defaults if file is unreadable or malformed
        return RepoDoctorConfig()
