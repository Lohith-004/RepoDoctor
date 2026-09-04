"""Entry point for running RepoDoctor via python -m repodoctor."""

from __future__ import annotations

import sys

from repodoctor.cli import main

if __name__ == "__main__":
    sys.exit(main())
