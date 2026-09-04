"""RepoDoctor: Local-first repository health analyzer."""

from __future__ import annotations

__version__ = "0.1.0"

from repodoctor.context import RepositoryContext
from repodoctor.models import (
    Category,
    Finding,
    PassedCheck,
    ScanResult,
    Severity,
    SkippedCheck,
)
from repodoctor.scanner import RepositoryScanner

__all__ = [
    "__version__",
    "RepositoryScanner",
    "RepositoryContext",
    "ScanResult",
    "Finding",
    "PassedCheck",
    "SkippedCheck",
    "Severity",
    "Category",
]
