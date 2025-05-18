"""
CLI entry point for the code_analysis package.

This script scans source files, dispatches analysis jobs in parallel,
collects results, and writes a summary report to disk. It is designed
to be used both as a standalone script and as an importable module.
"""

# pylint: disable=line-too-long

import os
import glob
import json
import logging
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from code_analysis.config import settings
from code_analysis.models import AnalysisSummary
from code_analysis.registry import AnalyzerRegistry

def detect_language(filepath: str) -> str:
    """
    Detect the programming language based on file extension.
    Supports Python, JavaScript, TypeScript, C#, and Ruby.
    """
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".py":
        return "python"
    if ext in [".js", ".jsx"]:
        return "javascript"
    if ext in [".ts", ".tsx"]:
        return "typescript"
    if ext in [".cs"]:
        return "csharp"
    if ext in [".rb"]:
        return "ruby"
    return "unknown"

def analyze_file(filepath):
    """
    Analyze a single file using the appropriate analyzer.
    """
    language = detect_language(filepath)
    analyzer_cls = AnalyzerRegistry.get_analyzer(language)
    if analyzer_cls is None:
        logging.error("No analyzer registered for language: %s (%s)", language, filepath)
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            code = f.read()
        analyzer = analyzer_cls(filepath, code)
        result = analyzer.analyze()
        # Persist result to disk for resumability
        output_dir = settings.ANALYSIS_OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, os.path.basename(filepath) + ".json")
        with open(output_file, "w", encoding="utf-8") as out_f:
            json.dump(result.model_dump(), out_f, indent=2)
        return result
    except (OSError, UnicodeDecodeError, TypeError) as e:
        logging.error("Failed to analyze %s: %s", filepath, e)
        return None

def main():
    """
    Main entry point for the CLI.
    """
    parser = argparse.ArgumentParser(description="Mercator Code Analysis Toolkit")
    parser.add_argument("--language", type=str, default=None, help="Only analyze files of this language (e.g. csharp, python)")
    parser.add_argument("--output-format", type=str, default="json", help="Output format: json (default)")
    parser.add_argument("directory", type=str, nargs="?", default=".", help="Directory to analyze (default: current directory)")
    args = parser.parse_args()

    # Gather files for all supported languages
    patterns = ["**/*.py", "**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.cs", "**/*.rb"]
    files = []
    for pattern in patterns:
        files.extend(glob.glob(os.path.join(args.directory, pattern), recursive=True))
    # Only keep files for which an analyzer is registered
    files = [f for f in files if AnalyzerRegistry.get_analyzer(detect_language(f)) is not None]
    if args.language:
        files = [f for f in files if detect_language(f) == args.language]
    results = []
    errors = []
    with ThreadPoolExecutor(max_workers=settings.MAX_WORKERS) as executor:
        futures = {executor.submit(analyze_file, f): f for f in files}
        for future in tqdm(as_completed(futures), total=len(futures)):
            try:
                result = future.result()
                if result:
                    results.append(result)
                else:
                    errors.append("Analysis failed or unsupported language.")
            except (OSError, UnicodeDecodeError, TypeError) as e:
                logging.error("Failed to analyze %s: %s", futures[future], e)
                errors.append(str(e))
    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors
    )
    output_path = os.path.join(settings.ANALYSIS_OUTPUT_DIR, f"summary.{args.output_format}")
    os.makedirs(settings.ANALYSIS_OUTPUT_DIR, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary.model_dump(), f, indent=2)
    logging.info("Analysis complete. Summary written to %s", output_path)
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
    metrics_totals = {}
    metrics_counts = 0
    for result in results:
        if hasattr(result, 'metrics') and isinstance(result.metrics, dict):
            for k, v in result.metrics.items():
                if isinstance(v, (int, float)):
                    metrics_totals.setdefault(k, 0)
                    metrics_totals[k] += v
            metrics_counts += 1
    if metrics_counts > 0:
        for k, v in metrics_totals.items():
            avg = v / metrics_counts
            print(f"{k}: total={v}, avg={avg:.2f}")
    else:
        print("No metrics found.")

if __name__ == "__main__":
    main()
