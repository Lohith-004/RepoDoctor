"""JSON reporter for machine-readable scan results."""

from __future__ import annotations

import json
from repodoctor import __version__
from repodoctor.models import ScanResult
from repodoctor.reporting.base import BaseReporter


class JsonReporter(BaseReporter):
    """Formats scan results into structured, indent-formatted JSON."""

    def __init__(self, indent: int = 2) -> None:
        self.indent = indent

    def render(self, result: ScanResult) -> str:
        data = result.to_dict()
        data["repodoctor_version"] = __version__
        return json.dumps(data, indent=self.indent, sort_keys=False)
