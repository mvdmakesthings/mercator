"""
CLI entry point for the code_analysis package.

This script scans source files, dispatches analysis jobs in parallel,
collects results, and writes a summary report to disk. It is designed
to be used both as a standalone script and as an importable module.
"""

import os
import glob
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from code_analysis.config import settings
from code_analysis.logging import get_logger
from code_analysis.models import AnalysisSummary
from code_analysis.registry import AnalyzerRegistry

logger = get_logger("code_analysis.cli")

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
        logger.error("No analyzer registered for language: %s (%s)", language, filepath)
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
            json.dump(result.dict(), out_f, indent=2)
        return result
    except Exception as e:
        logger.error("Failed to analyze %s: %s", filepath, e)
        return None

def main():
    """
    Main entry point for the CLI.

    - Finds all source files to analyze for supported languages.
    - Runs analysis in parallel using ThreadPoolExecutor.
    - Displays a progress bar using tqdm.
    - Collects results and errors.
    - Writes a summary report to disk.
    """
    # Gather files for all supported languages
    patterns = ["**/*.py", "**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.cs", "**/*.rb"]
    files = []
    for pattern in patterns:
        files.extend(glob.glob(pattern, recursive=True))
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
            except Exception as e:
                logger.error("Failed to analyze %s: %s", futures[future], e)
                errors.append(str(e))
    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors
    )
    output_path = os.path.join(settings.ANALYSIS_OUTPUT_DIR, "summary.json")
    os.makedirs(settings.ANALYSIS_OUTPUT_DIR, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary.dict(), f, indent=2)
    logger.info("Analysis complete. Summary written to %s", output_path)

if __name__ == "__main__":
    main()
