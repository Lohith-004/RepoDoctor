"""Reporting module providing Terminal, JSON, and Markdown formatters."""

from __future__ import annotations

from repodoctor.reporting.base import BaseReporter
from repodoctor.reporting.json import JsonReporter
from repodoctor.reporting.markdown import MarkdownReporter
from repodoctor.reporting.terminal import TerminalReporter

__all__ = [
    "BaseReporter",
    "TerminalReporter",
    "JsonReporter",
    "MarkdownReporter",
    "get_reporter",
]


def get_reporter(
    format_name: str = "terminal",
    color: bool | None = None,
    verbose: bool = False,
) -> BaseReporter:
    """Factory function returning the appropriate reporter instance."""
    fmt = format_name.lower().strip()
    if fmt == "terminal":
        return TerminalReporter(color=color, verbose=verbose)
    elif fmt == "json":
        return JsonReporter()
    elif fmt in ("markdown", "md"):
        return MarkdownReporter()
    else:
        raise ValueError(f"Unknown output format: '{format_name}'. Supported: 'terminal', 'json', 'markdown'.")
