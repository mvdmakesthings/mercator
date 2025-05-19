"""
CLI entry point for the code_analysis package.

This script scans source files, dispatches analysis jobs in parallel,
collects results, and writes a summary report to disk. It is designed
to be used both as a standalone script and as an importable module.
"""
# pylint: disable=line-too-long
import os
import argparse
from code_analysis.config import settings
from code_analysis.core import analyze_files, create_analysis_summary

def main():
    """
    Main entry point for the CLI.
    """
    parser = argparse.ArgumentParser(description="Mercator Code Analysis Toolkit")
    parser.add_argument("--language", type=str, default=None, help="Only analyze files of this language (e.g. csharp, python)")
    parser.add_argument("--output-format", type=str, default="json", help="Output format: json (default)")
    parser.add_argument("directory", type=str, nargs="?", default=".", help="Directory to analyze (default: current directory)")
    args = parser.parse_args()

    # Run analysis (tqdm will be used in a future enhancement)
    results, errors = analyze_files(
        directory=args.directory,
        language=args.language,
        output_dir=settings.ANALYSIS_OUTPUT_DIR,
        max_workers=settings.MAX_WORKERS
    )

    # Create and save summary
    output_path = os.path.join(settings.ANALYSIS_OUTPUT_DIR, f"summary.{args.output_format}")
    
    summary = create_analysis_summary(
        results=results,
        errors=errors,
        output_path=output_path,
        output_format=args.output_format
    )

    # Print summary to console
    print("\n===== Analysis Summary =====")
    print(f"Analyzed files: {summary.analyzed_files}")
    print(f"Failed files: {summary.failed_files}")
    if summary.errors:
        print("Errors:")
        for err in summary.errors:
            print(f"  - {err}")
    else:
        print("No errors.")

    # Print metrics summary
    print("\n===== Metrics Summary =====")
    if summary.metrics_summary["totals"]:
        for k in summary.metrics_summary["totals"]:
            print(f"{k}: total={summary.metrics_summary['totals'][k]}, avg={summary.metrics_summary['averages'][k]:.2f}")
    else:
        print("No metrics found.")

if __name__ == "__main__":
    main()
