"""
CLI entry point for the code_analysis package.

This script scans source files, dispatches analysis jobs in parallel,
collects results, and writes a summary report to disk. It is designed
to be used both as a standalone script and as an importable module.
"""
import argparse
import logging
import os
import sys  # Added sys import
import time
import re
from colorama import Fore, Style, init
import tabulate

from code_analysis.config import get_default_config
from code_analysis.core import (
    analyze_files,
    create_analysis_summary,
    AnalysisContext,
)
from code_analysis.metrics.registration import register_default_extractors
from code_analysis.reporting.metrics_summary import display_metrics_summary
from code_analysis.reporting.llm_report_generator import (
    generate_llm_report,
    extract_code_smells_from_results,
)
from code_analysis.utils.logging_utils import (
    get_cli_logger,
    get_logger,
    configure_file_logger,
)
from code_analysis.utils.streaming import estimate_repository_size

logger = get_logger(__name__)
cli_logger = get_cli_logger()

_tqdm = None
HAS_TQDM = False
try:
    from tqdm import tqdm as _tqdm_imported

    _tqdm = _tqdm_imported
    HAS_TQDM = True
except ImportError:
    pass  # _tqdm remains None, HAS_TQDM remains False


def format_progress_bar(current: int, total: int, bar_length: int = 50) -> str:
    """
    Format a simple ASCII progress bar for terminal display.

    Used when tqdm is not available to provide basic progress feedback.

    Args:
        current: Current progress count (number of files processed)
        total: Total number of files to process
        bar_length: Length of the progress bar in characters (default: 50)

    Returns:
        Formatted string containing ASCII progress bar with percentage and counts
        Example: "[----------->           ] 25.0% (5/20)"
    """
    percent = float(current) * 100 / total
    arrow = "-" * int(percent / 100 * bar_length - 1) + ">"
    spaces = " " * (bar_length - len(arrow))
    return f"[{arrow}{spaces}] {percent:.1f}% ({current}/{total})"


def progress_callback(progress_bar, current: int, total: int) -> None:
    """
    Progress callback that updates the progress bar during analysis.

    Args:
        progress_bar: tqdm progress bar instance (or None if tqdm not available)
        current: Current number of files processed
        total: Total number of files to process
    """
    if HAS_TQDM and progress_bar is not None:  # Check progress_bar is not None
        progress_bar.update(1)
    else:
        # Simple progress output for terminals without tqdm
        sys.stdout.write("\r" + format_progress_bar(current, total))
        sys.stdout.flush()


def print_pretty_summary(summary_str: str) -> None:
    """
    Print the analysis summary to the console with color-coded formatting.

    Applies ANSI color codes to highlight different sections of the summary:
    - Critical/High issues in red/magenta
    - Warnings in yellow
    - Normal metrics in green
    - Headers in cyan

    Args:
        summary_str: Raw summary text to format and print
    """
    init(autoreset=True)

    # Highlight section headers
    summary_str = re.sub(
        r"^=+ Analysis Summary =+$",
        lambda m: f"{Style.BRIGHT}{Fore.CYAN}{m.group(0)}{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(CRITICAL ISSUES:)",
        f"{Fore.RED}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(HIGH ISSUES:)",
        f"{Fore.MAGENTA}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(WARNING ISSUES:)",
        f"{Fore.YELLOW}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(NORMAL METRICS:)",
        f"{Fore.GREEN}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(FILES NEEDING MOST ATTENTION:)",
        f"{Fore.RED}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(Overall Codebase Health:)",
        f"{Fore.CYAN}{Style.BRIGHT}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )
    summary_str = re.sub(
        r"^(Files Analyzed:)",
        f"{Fore.CYAN}\\1{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )

    # Highlight bullet points
    summary_str = re.sub(
        r"^\s*•",
        f"{Fore.WHITE}{Style.BRIGHT}•{Style.RESET_ALL}",
        summary_str,
        flags=re.MULTILINE,
    )

    # Print to stdout
    print(summary_str)


def main() -> None:
    """
    Main entry point for the CLI.
    """
    # Register all built-in metric extractors
    # This must be called before any analysis is performed
    register_default_extractors()

    parser = argparse.ArgumentParser(description="Mercator Code Analysis Toolkit")
    parser.add_argument(
        "--language",
        type=str,
        default=None,
        help="Only analyze files of this language (e.g. csharp, python)",
    )
    parser.add_argument(
        "--output-format",
        type=str,
        default="json",
        help="Output format: json (default)",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=100,
        help="Number of files to process in each chunk",
    )
    parser.add_argument(
        "--no-progress", action="store_true", help="Disable progress bar"
    )
    parser.add_argument(
        "--log-file", type=str, help="Path to log file for detailed logging"
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Increase verbosity (can be used multiple times: -v, -vv, -vvv)",
    )
    parser.add_argument(
        "directory",
        type=str,
        nargs="?",
        default=".",
        help="Directory to analyze (default: current directory)",
    )
    parser.add_argument(
        "--show-detailed-metrics",
        action="store_true",
        help="Show detected code areas (file and lines) for key metrics",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory for analysis results (default: <analyzed_dir>/analysis_output)",
    )
    parser.add_argument(
        "--skip-dependencies",
        action="store_true",
        help="Skip dependency health analysis (faster, no external API calls)",
    )
    parser.add_argument(
        "-s",
        "--source-only",
        action="store_true",
        help="[DEPRECATED] Source-only filtering is now enabled by default. This flag is kept for backward compatibility.",
    )
    parser.add_argument(
        "-a",
        "--all-files",
        action="store_true",
        help="Analyze ALL files including tests, infrastructure, and build artifacts (disables default source-only filtering)",
    )
    parser.add_argument(
        "--source-preset",
        type=str,
        default="balanced",
        choices=["strict", "balanced", "permissive"],
        help="Source filtering preset: strict (minimal), balanced (recommended), permissive (light filtering)",
    )
    parser.add_argument(
        "--source-config",
        type=str,
        default=None,
        help="Path to .mercatorrc.json configuration file",
    )
    parser.add_argument(
        "--show-filters",
        action="store_true",
        help="Show what would be included/excluded without running analysis",
    )
    args = parser.parse_args()

    # Set verbosity level based on -v flag
    if args.verbose > 0:
        # Map verbosity levels: -v → INFO, -vv → DEBUG, -vvv → NOTSET (all messages)
        verbosity_levels = [
            logging.INFO,
            logging.DEBUG,
            0,
        ]  # 0 is NOTSET (all messages)
        # Use min to ensure we don't go out of bounds if user specifies -vvvv...
        verbosity_level = verbosity_levels[
            min(args.verbose - 1, len(verbosity_levels) - 1)
        ]
        # Override the root logger level
        logging.getLogger().setLevel(verbosity_level)
        # Get level name from the reverse mapping (int -> str)
        level_to_name = {v: k for k, v in logging.getLevelNamesMapping().items()}
        level_name = level_to_name.get(verbosity_level, f"Level {verbosity_level}")
        logger.info("Verbosity level set to %s", level_name)

    # Set up file logging if requested
    if args.log_file:
        configure_file_logger("code_analysis", args.log_file, level="DEBUG")
        logger.info("Detailed logging enabled to %s", args.log_file)

    # Estimate repository size
    logger.info("Scanning repository...")
    file_count, total_size = estimate_repository_size(args.directory)
    logger.info(
        "Found %d files to analyze (%.1f MB)", file_count, total_size / (1024 * 1024)
    )

    # Setup progress tracking
    progress_bar = None
    callback = None  # Initialize callback
    if not args.no_progress:
        if HAS_TQDM and _tqdm is not None:  # Check _tqdm is not None
            progress_bar = _tqdm(total=file_count, desc="Analyzing files", unit="file")
            # Ensure progress_bar is passed to the callback if it's not None
            callback = lambda current, total: progress_callback(
                progress_bar, current, total
            )
        else:
            logger.info("Analysis progress:")
            # Pass None for progress_bar if tqdm is not available
            callback = lambda current, total: progress_callback(None, current, total)

    # Start timer
    start_time = time.time()

    # Get configuration instance
    config = get_default_config()
    config.language = args.language
    config.chunk_size = args.chunk_size
    # Use --output-dir if provided, otherwise default to <analyzed_dir>/analysis_output
    config.output_dir = args.output_dir if args.output_dir else os.path.join(args.directory, "analysis_output")
    config.skip_dependencies = args.skip_dependencies

    # Determine source filtering mode
    # Source-only is now DEFAULT (v2.0+)
    # --all-files explicitly disables it
    # --source-only is kept for backward compatibility but is now redundant
    source_only_enabled = not args.all_files

    # Create output directory if it doesn't exist (unless just showing filters)
    if config.output_dir and not args.show_filters:
        os.makedirs(config.output_dir, exist_ok=True)

    # --- Analysis phase ---
    # Create analysis context (will be reused for summary to preserve exclusion stats)
    analysis_context = AnalysisContext.create(
        language=args.language,
        output_dir=config.output_dir,
        max_workers=config.max_workers,
        chunk_size=args.chunk_size,
        progress_callback=callback,
        skip_dependencies=config.skip_dependencies,
        source_only=source_only_enabled,
        source_filter_preset=args.source_preset,
        source_config_path=args.source_config,
        show_filters=args.show_filters,
    )

    results, errors = analyze_files(
        directory=args.directory,
        context=analysis_context
    )

    # If just showing filters, exit here
    if args.show_filters:
        logger.info("Exiting after showing filter summary (--show-filters)")
        return

    # --- Summary phase ---
    if config.output_dir:
        output_path = os.path.join(
            config.output_dir, f"summary.{args.output_format}"
        )
        # Update context output path for summary writing
        analysis_context.config.output_path = output_path
    else:
        output_path = None

    # Reuse same context to preserve exclusion statistics
    summary = create_analysis_summary(
        results=results,
        errors=errors,
        context=analysis_context
    )

    # Generate LLM-optimized report
    if config.output_dir:
        try:
            # Extract code smells from results
            smells = extract_code_smells_from_results(results)

            # Prepare summary dict with codebase metrics
            llm_summary = {
                'total_files': summary.analyzed_files,
                'failed_files': summary.failed_files,
                'total_classes': len([c for r in results for c in r.classes]),
                'total_methods': sum(
                    len(result.functions) +
                    sum(len(cls.methods) for cls in result.classes)
                    for result in results
                ),
                **summary.codebase_metrics  # Spread all codebase metrics
            }

            # Generate LLM report
            llm_report_path = os.path.join(config.output_dir, "analysis_report.md")
            summary_json_path = os.path.join(config.output_dir, "summary.json")

            generate_llm_report(
                summary=llm_summary,
                smells=smells,
                analyzed_dir=args.directory,
                output_path=llm_report_path,
                summary_json_path=summary_json_path
            )
        except Exception as e:
            cli_logger.warning(f"Failed to generate LLM report: {e}")
            logger.debug(f"LLM report generation error details:", exc_info=True)

    # If --show-detailed-metrics is set, print detected code areas for key metrics
    if args.show_detailed_metrics:
        key_metrics = [
            'dead_methods', 'duplicated_lines', 'max_children', 'max_cyclomatic_complexity',
            'max_fan_in', 'max_fan_out', 'max_method_length', 'max_nesting_depth',
            'max_rfc', 'min_method_length', 'blank_lines', 'comment_lines', 'max_cbo',
            'max_inheritance_depth', 'max_lcom', 'total_api_surface_area'
        ]
        print("\n--- Detected Code Areas for Key Metrics ---")

        for metric in key_metrics:
            print(f"\nMetric: {metric}")
            rows = []
            for result in results:
                # Extract detailed areas from result.metrics if available
                areas = result.metrics.get(f"{metric}_details") or result.metrics.get(f"{metric}_code_areas")
                if areas:
                    # areas expected to be list of dicts with file, class, method, lines info
                    for area in areas:
                        file = area.get('file') or result.filepath
                        cls = area.get('class') or ''
                        method = area.get('method') or ''
                        lines = area.get('lines') or ''
                        rows.append([file, cls, method, lines])
            if rows:
                print(tabulate.tabulate(rows, headers=["File", "Class", "Method", "Lines"]))
            else:
                print("  No detailed code areas found.")

    # Calculate elapsed time
    elapsed = time.time() - start_time

    # Close progress bar if using tqdm
    if progress_bar is not None and HAS_TQDM:  # Check progress_bar is not None
        progress_bar.close()
    elif not args.no_progress:
        cli_logger.info("")  # New line after progress bar

    cli_logger.info("")

    # Build exclusion summary if filtering was enabled
    exclusion_text = ""
    if summary.filtering_enabled and summary.total_files_excluded > 0:
        exclusion_text = f"\n⏭️  Excluded: {summary.total_files_excluded} files from analysis\n"
        # Sort by count (descending) and show top exclusions
        sorted_dirs = sorted(summary.excluded_directories.items(), key=lambda x: x[1], reverse=True)
        for dir_name, count in sorted_dirs[:5]:  # Show top 5
            exclusion_text += f"   • {count} files in {dir_name}/ \n"
        if len(sorted_dirs) > 5:
            exclusion_text += f"   • ... and {len(sorted_dirs) - 5} more directories\n"
        exclusion_text += f"\n💡 Tip: Use --all-files to analyze everything\n"

    print_pretty_summary(
        "===== Analysis Summary =====\n"
        + f"✅ Analyzed: {summary.analyzed_files} source files\n"
        + f"❌ Failed: {summary.failed_files} files\n"
        + exclusion_text
        + f"⏱️  Total time: {elapsed:.2f} seconds\n"
        + (
            "\nErrors:\n"
            + "\n".join(f"  - {e}" for e in summary.errors[:10])
            + (
                f"\n  ... and {len(summary.errors) - 10} more errors"
                if len(summary.errors) > 10
                else ""
            )
            if summary.errors
            else "No errors.\n"
        )
        + "\n"
        + display_metrics_summary(summary.codebase_metrics, detailed=True)
    )


if __name__ == "__main__":
    main()
