"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
import os
import json
import logging
from typing import List, Optional, Tuple, Dict, Callable, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from code_analysis.registry import AnalyzerRegistry
from code_analysis.models import FileAnalysisResult, AnalysisSummary
from code_analysis.utils.streaming import (
    stream_process_file, 
    chunked_file_list,
    estimate_repository_size
)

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

def analyze_file(filepath: str, output_dir: Optional[str] = None, use_streaming: bool = True) -> Optional[FileAnalysisResult]:
    """
    Analyze a single file using the appropriate analyzer.

    Args:
        filepath: Path to the file to analyze
        output_dir: Optional directory to write individual file analysis results
        use_streaming: Whether to use streaming I/O for large files

    Returns:
        FileAnalysisResult object or None if analysis fails
    """
    language = detect_language(filepath)
    analyzer_cls = AnalyzerRegistry.get_analyzer(language)
    if analyzer_cls is None:
        logging.error("No analyzer registered for language: %s (%s)", language, filepath)
        return None

    # Create a new analyzer for each file instead of pooling complete analyzers
    # This avoids issues with required constructor parameters
    try:
        if use_streaming and os.path.getsize(filepath) > 1024 * 1024:  # Use streaming for files > 1MB
            def process_content(content):
                analyzer = analyzer_cls(filepath, content)
                return analyzer.analyze()

            result = stream_process_file(filepath, process_content)
        else:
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
    max_workers: int = 4,
    chunk_size: int = 100,
    progress_callback: Optional[Callable[[int, int], None]] = None
) -> Tuple[List[FileAnalysisResult], List[str]]:
    """
    Analyze all supported files in the given directory.

    Args:
        directory: Root directory to search for files
        language: Optional filter to only analyze files of a specific language
        output_dir: Optional directory to write individual file analysis results
        max_workers: Number of parallel analysis workers
        chunk_size: Number of files to process in each chunk
        progress_callback: Optional callback function for reporting progress

    Returns:
        Tuple containing (list of FileAnalysisResult objects, list of error messages)
    """
    results = []
    errors = []
    patterns = ["**/*.py", "**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.cs", "**/*.rb"]

    # Estimate total repository size for progress reporting
    file_count, _ = estimate_repository_size(directory)
    completed_files = 0

    # Process files in chunks to reduce memory usage for large repositories
    for file_chunk in chunked_file_list(directory, patterns, chunk_size=chunk_size):
        # Only keep files for which an analyzer is registered
        files = [f for f in file_chunk if AnalyzerRegistry.get_analyzer(detect_language(f)) is not None]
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

                # Update progress
                completed_files += 1
                if progress_callback:
                    progress_callback(completed_files, file_count)

    return results, errors

def evaluate_metrics(metrics: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, str]:
    """
    Evaluate metrics against thresholds defined in the configuration.

    Args:
        metrics: Calculated metrics.
        config: Configuration with thresholds.

    Returns:
        Dictionary with pass/fail status for each metric.
    """
    results = {}
    for metric, value in metrics.items():
        if metric in config["metrics"]:
            threshold = config["metrics"][metric]
            metric_type = threshold.get("type", "total")
            
            # Check if higher values are better for this metric
            higher_is_better = threshold.get("higherIsBetter", False)
            
            if metric_type in ("total", "average", "value"):
                min_val = threshold["min"]
                max_val = threshold["max"]
                
                if higher_is_better:
                    results[metric] = "pass" if value >= min_val else "fail"
                else:
                    results[metric] = "pass" if min_val <= value <= max_val else "fail"
                    
            elif metric_type == "percentage":
                min_val = threshold["min"]
                max_val = threshold["max"]
                
                # Check how severity is defined for this metric
                if "severity" in threshold and isinstance(threshold["severity"].get("warning"), list):
                    # Handle range-based severity thresholds [min, max]
                    warning_range = threshold["severity"].get("warning", [min_val, max_val])
                    results[metric] = "pass" if warning_range[0] <= value <= warning_range[1] else "fail"
                else:
                    # Handle simple min/max thresholds
                    if higher_is_better:
                        results[metric] = "pass" if value >= min_val else "fail"
                    else:
                        results[metric] = "pass" if min_val <= value <= max_val else "fail"
    
    return results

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

    # Load configuration and evaluate metrics
    from code_analysis.config import settings
    config = settings.load_metrics_config()
    evaluation = evaluate_metrics(metrics_summary["averages"], config)

    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors,
        results=results,
        metrics_summary=metrics_summary,
        evaluation=evaluation  # Add evaluation results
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
    metrics_counts = {}  # Track count for each metric separately

    for result in results:
        if hasattr(result, 'metrics') and isinstance(result.metrics, dict):
            for k, v in result.metrics.items():
                if isinstance(v, (int, float)):
                    metrics_totals.setdefault(k, 0)
                    metrics_counts.setdefault(k, 0)
                    metrics_totals[k] += v
                    metrics_counts[k] += 1

    summary = {"totals": {}, "averages": {}, "percentages": {}}
    
    # Calculate averages based on per-metric counts
    for k, v in metrics_totals.items():
        if metrics_counts[k] > 0:
            avg = v / metrics_counts[k]
            summary["totals"][k] = v
            summary["averages"][k] = avg
            
            # Add percentage calculations where applicable
            if k.startswith("percent_") or k.endswith("_ratio") or k == "comment_density":
                summary["percentages"][k] = avg

    return summary
