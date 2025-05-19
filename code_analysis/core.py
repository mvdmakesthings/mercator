"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
import os
import glob
import json
import logging
from typing import List, Optional, Tuple, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
from code_analysis.registry import AnalyzerRegistry
from code_analysis.models import FileAnalysisResult, AnalysisSummary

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

def analyze_file(filepath: str, output_dir: Optional[str] = None) -> Optional[FileAnalysisResult]:
    """
    Analyze a single file using the appropriate analyzer.
    
    Args:
        filepath: Path to the file to analyze
        output_dir: Optional directory to write individual file analysis results
        
    Returns:
        FileAnalysisResult object or None if analysis fails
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
        # Persist result to disk if output directory is specified
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            output_file = os.path.join(output_dir, os.path.basename(filepath) + ".json")
            with open(output_file, "w", encoding="utf-8") as out_f:
                json.dump(result.model_dump(), out_f, indent=2)
        return result
    except (OSError, UnicodeDecodeError, TypeError) as e:
        logging.error("Failed to analyze %s: %s", filepath, e)
        return None

def analyze_files(
    directory: str = ".",
    language: Optional[str] = None,
    output_dir: Optional[str] = None,
    max_workers: int = 4
) -> Tuple[List[FileAnalysisResult], List[str]]:
    """
    Analyze all supported files in the given directory.
    
    Args:
        directory: Root directory to search for files
        language: Optional filter to only analyze files of a specific language
        output_dir: Optional directory to write individual file analysis results
        max_workers: Number of parallel analysis workers
        
    Returns:
        Tuple containing (list of FileAnalysisResult objects, list of error messages)
    """
    results = []
    errors = []
    patterns = ["**/*.py", "**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.cs", "**/*.rb"]
    files = []
    for pattern in patterns:
        files.extend(glob.glob(os.path.join(directory, pattern), recursive=True))
    # Only keep files for which an analyzer is registered
    files = [f for f in files if AnalyzerRegistry.get_analyzer(detect_language(f)) is not None]
    if language:
        files = [f for f in files if detect_language(f) == language]

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(analyze_file, f, output_dir): f for f in files}
        for future in as_completed(futures):
            try:
                result = future.result()
                if result:
                    results.append(result)
                else:
                    errors.append(f"Analysis failed for {futures[future]}")
            except (OSError, UnicodeDecodeError, TypeError) as e:
                logging.error("Failed to analyze %s: %s", futures[future], e)
                errors.append(str(e))

    return results, errors

def create_analysis_summary(
    results: List[FileAnalysisResult], 
    errors: List[str], 
    output_path: Optional[str] = None, 
    output_format: str = "json"
) -> AnalysisSummary:
    """
    Create an AnalysisSummary object from analysis results and optionally write to disk.
    
    Args:
        results: List of FileAnalysisResult objects
        errors: List of error messages
        output_path: Optional path to write summary to disk
        output_format: Output format (currently only "json" is supported)
        
    Returns:
        AnalysisSummary object
    """
    metrics_summary = calculate_metrics_summary(results)

    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors,
        results=results,
        metrics_summary=metrics_summary
    )
    

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summary.model_dump(), f, indent=2)
        logging.info("Analysis complete. Summary written to %s", output_path)

    return summary

def calculate_metrics_summary(results: List[FileAnalysisResult]) -> Dict[str, Dict[str, float]]:
    """
    Calculate metrics totals and averages from analysis results.
    
    Args:
        results: List of FileAnalysisResult objects
        
    Returns:
        Dictionary containing metric totals and averages
    """
    metrics_totals = {}
    metrics_counts = 0

    for result in results:
        if hasattr(result, 'metrics') and isinstance(result.metrics, dict):
            for k, v in result.metrics.items():
                if isinstance(v, (int, float)):
                    metrics_totals.setdefault(k, 0)
                    metrics_totals[k] += v
            metrics_counts += 1

    summary = {"totals": {}, "averages": {}}
    if metrics_counts > 0:
        for k, v in metrics_totals.items():
            avg = v / metrics_counts
            summary["totals"][k] = v
            summary["averages"][k] = avg

    return summary
