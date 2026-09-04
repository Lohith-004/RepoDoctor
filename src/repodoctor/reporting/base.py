"""Base reporter interface for scan output formatting."""

from __future__ import annotations

from abc import ABC, abstractmethod

from repodoctor.models import ScanResult


class BaseReporter(ABC):
    """Abstract base class for scan result formatters."""

    @abstractmethod
    def render(self, result: ScanResult) -> str:
        """Render scan result into a formatted string."""
        raise NotImplementedError
