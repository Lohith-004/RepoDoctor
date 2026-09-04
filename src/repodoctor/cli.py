"""Command Line Interface (CLI) entry point for RepoDoctor."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from repodoctor import __version__
from repodoctor.config import load_config
from repodoctor.reporting import get_reporter
from repodoctor.scanner import RepositoryScanner


def build_parser() -> argparse.ArgumentParser:
    """Construct command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="repodoctor",
        description="RepoDoctor: Local-first repository health analyzer.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  repodoctor .                      # Analyze current repository\n"
            "  repodoctor /path/to/repo          # Analyze specific repository\n"
            "  repodoctor . --fail-under 80      # Exit with code 1 if score < 80\n"
            "  repodoctor . --format markdown    # Generate Markdown report\n"
            "  repodoctor . --format json -o report.json\n"
        ),
    )

    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to repository directory (default: current directory).",
    )

    parser.add_argument(
        "-f",
        "--format",
        choices=["terminal", "json", "markdown"],
        default=None,
        help="Report output format (default: terminal).",
    )

    parser.add_argument(
        "--fail-under",
        type=int,
        default=None,
        metavar="SCORE",
        help="Minimum overall score (0-100) required to pass; exits with 1 if failed.",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        metavar="FILE",
        help="Write report output to specified file instead of stdout.",
    )

    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=None,
        metavar="FILE",
        help="Path to custom configuration file (repodoctor.toml or pyproject.toml).",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable ANSI color output.",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        default=False,
        help="Display verbose details, including passed checks.",
    )

    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        default=False,
        help="Suppress non-essential messages.",
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        default=False,
        help="Display full Python tracebacks upon internal errors.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show RepoDoctor version and exit.",
    )

    return parser


def main(args: Sequence[str] | None = None) -> int:
    """Main execution function returning exit code."""
    # Ensure stdout/stderr safely replace unencodable characters on legacy/restricted consoles
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="replace")
        except Exception:
            pass
    if hasattr(sys.stderr, "reconfigure"):
        try:
            sys.stderr.reconfigure(errors="replace")
        except Exception:
            pass

    parser = build_parser()
    parsed_args = parser.parse_args(args)

    target_path = Path(parsed_args.path).resolve()

    # Validate target path
    if not target_path.exists():
        sys.stderr.write(f"Error: Repository path does not exist: {target_path}\n")
        return 2

    if not target_path.is_dir():
        sys.stderr.write(f"Error: Target path is a file, not a directory: {target_path}\n")
        return 2

    try:
        # Load configuration
        config = load_config(repo_root=target_path, config_file=parsed_args.config)

        # CLI flags override configuration settings
        format_name = parsed_args.format or config.format or "terminal"
        fail_under = parsed_args.fail_under if parsed_args.fail_under is not None else config.fail_under
        no_color = parsed_args.no_color or config.no_color
        verbose = parsed_args.verbose or config.verbose

        # Execute scanner
        scanner = RepositoryScanner(config=config)
        scan_result = scanner.scan(target_path)

        # Format output
        color_enabled = False if no_color else None
        reporter = get_reporter(format_name=format_name, color=color_enabled, verbose=verbose)
        report_text = reporter.render(scan_result)

        # Output report
        if parsed_args.output:
            try:
                parsed_args.output.parent.mkdir(parents=True, exist_ok=True)
                parsed_args.output.write_text(report_text, encoding="utf-8")
                if not parsed_args.quiet:
                    sys.stdout.write(f"Report saved to {parsed_args.output}\n")
            except OSError as write_err:
                sys.stderr.write(f"Error: Could not write output to {parsed_args.output}: {write_err}\n")
                return 2
        else:
            sys.stdout.write(report_text)
            if not report_text.endswith("\n"):
                sys.stdout.write("\n")
            sys.stdout.flush()

        # Evaluate fail-under threshold
        if fail_under is not None:
            if scan_result.overall_score < fail_under:
                if not parsed_args.quiet:
                    sys.stderr.write(
                        f"\nFailure: Overall score ({scan_result.overall_score}/100) is below "
                        f"the required threshold of {fail_under}/100.\n"
                    )
                return 1

        return 0

    except PermissionError as perm_err:
        sys.stderr.write(f"Error: Permission denied: {perm_err}\n")
        return 2
    except KeyboardInterrupt:
        sys.stderr.write("\nScan interrupted by user.\n")
        return 130
    except Exception as err:
        if parsed_args.debug:
            raise
        sys.stderr.write(f"Internal error: {err}\n")
        sys.stderr.write("Run with --debug to see the complete traceback.\n")
        return 3


if __name__ == "__main__":
    sys.exit(main())
