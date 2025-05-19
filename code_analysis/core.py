"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
import os
import json
import logging
from typing import List, Optional, Tuple, Callable, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from code_analysis.registry import AnalyzerRegistry
from code_analysis.models import FileAnalysisResult, AnalysisSummary
from code_analysis.utils.streaming import (
    stream_process_file,
    chunked_file_list,
    estimate_repository_size
)
from code_analysis.config import settings
from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_codebase_metrics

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
        import traceback
        logging.error("Failed to analyze %s: %s\n%s", filepath, e, traceback.format_exc())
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

def create_analysis_summary(
    results: List[FileAnalysisResult], 
    errors: List[str], 
    output_path: Optional[str] = None, 
    output_format: str = "json"
) -> AnalysisSummary:
    """
    Create an AnalysisSummary object from analysis results and optionally write to disk.
    Includes aggregated codebase-level metrics.

    Args:
        results: List of FileAnalysisResult objects
        errors: List of error messages
        output_path: Optional path to write summary to disk
        output_format: Output format (currently only "json" is supported)

    Returns:
        AnalysisSummary object
    """
    # Extract metrics from each file analysis result for aggregation
    file_metrics_list = []
    for result in results:
        if hasattr(result, 'metrics') and result.metrics:
            file_metrics = result.metrics.copy()
            file_metrics['filepath'] = result.filepath
            file_metrics_list.append(file_metrics)
    
    # Calculate codebase-level metrics if there are file metrics
    codebase_metrics = {}
    if file_metrics_list:
        codebase_metrics = calculate_codebase_metrics(file_metrics_list)
    
    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors,
        results=results,
        codebase_metrics=codebase_metrics
    )

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summary.model_dump(), f, indent=2)
        logging.info("Analysis complete. Summary written to %s", output_path)

    return summary

def display_metrics_summary(codebase_metrics: Dict[str, Any], detailed: bool = False) -> str:
    """
    Create a human-readable summary of codebase metrics with thresholds and status.
    
    Args:
        codebase_metrics: Dictionary of codebase-level metrics
        detailed: Whether to include detailed information about all metrics
        
    Returns:
        String containing the formatted summary
    """
    if not codebase_metrics:
        return "No codebase metrics available."
    
    try:
        metrics_config = settings.load_metrics_config()["metrics"]
        weights = settings.load_metrics_config().get("weights", {})
    except Exception as e:
        metrics_config = {}
        weights = {}
        logging.warning("Failed to load metrics configuration: %s", e)
    
    # Helper to format values and thresholds for display
    def _fmt_metric_value(val, metric_type):
        if metric_type == "percentage":
            if isinstance(val, (int, float)):
                return f"{val:.0f}%" if val > 1 else f"{val*100:.0f}%"
            if isinstance(val, (list, tuple)):
                return [f"{v:.0f}%" if v > 1 else f"{v*100:.0f}%" for v in val]
        return val
    
    # Format overall health score
    summary_lines = []
    
    if "overall_codebase_health" in codebase_metrics:
        health_score = codebase_metrics["overall_codebase_health"] * 100  # Convert to percentage
        summary_lines.append(f"Overall Codebase Health: {health_score:.1f}%")
    
    summary_lines.append(f"Files Analyzed: {codebase_metrics.get('files_analyzed', 0)}")
    summary_lines.append("")
    
    # Group metrics by their evaluation status
    metric_groups = {
        "critical": [],
        "high": [],
        "warning": [],
        "normal": [],
        "unknown": []
    }
    
    # Collect metrics with their details
    for metric_name, value in sorted(codebase_metrics.items()):
        # Skip special keys and derived metrics
        if (metric_name in ["files_analyzed", "file_metrics", "overall_codebase_health"] or
            any(metric_name.endswith(suffix) for suffix in ["_min", "_max", "_avg", "_total"]) or
            metric_name.endswith("_evaluation")):
            continue
        
        # Get evaluation results if available
        eval_key = f"{metric_name}_evaluation"
        evaluation = codebase_metrics.get(eval_key, {"severity": "unknown"})
        severity = evaluation.get("severity", "unknown")
        
        # Gather metric details
        metric_info = {
            "name": metric_name,
            "value": value,
            "severity": severity,
            "config": metrics_config.get(metric_name, {}),
            "evaluation": evaluation
        }
        
        # Group by severity
        if severity in metric_groups:
            metric_groups[severity].append(metric_info)
    
    # Format metrics by severity group
    for severity, metrics in [
        ("critical", metric_groups["critical"]), 
        ("high", metric_groups["high"]), 
        ("warning", metric_groups["warning"])
    ]:
        if metrics:
            summary_lines.append(f"\n{severity.upper()} ISSUES:")
            for metric in metrics:
                config = metric["config"]
                higher_is_better = config.get("higherIsBetter", False)
                metric_type = config.get("type", "")
                threshold_val = config.get("severity", {}).get(severity, 0)
                threshold = _fmt_metric_value(threshold_val, metric_type)
                if higher_is_better:
                    comparison = "below"
                else:
                    comparison = "above"
                threshold_info = (
                    f"{threshold}" if not isinstance(threshold, (list, tuple))
                    else f"outside [{threshold[0]}, {threshold[1]}]"
                )
                value = metric["value"]
                value_disp = _fmt_metric_value(value, metric_type) if metric_type == "percentage" else f"{value:.2f}"
                summary_lines.append(
                    f"  • {metric['name']}: {value_disp} "
                    f"({comparison} threshold {threshold_info}) - {config.get('description', '')}"
                )
    
    if detailed:
        # Add all metrics in normal state
        if metric_groups["normal"]:
            summary_lines.append("\nNORMAL METRICS:")
            for metric in metric_groups["normal"]:
                config = metric["config"]
                description = config.get("description", "")
                min_val = config.get("min", "N/A")
                max_val = config.get("max", "N/A")
                metric_type = config.get("type", "")
                min_disp = _fmt_metric_value(min_val, metric_type)
                max_disp = _fmt_metric_value(max_val, metric_type)
                bounds = f"(acceptable range: {min_disp} - {max_disp})"
                value = metric["value"]
                value_disp = _fmt_metric_value(value, metric_type) if metric_type == "percentage" else f"{value:.2f}"
                summary_lines.append(
                    f"  • {metric['name']}: {value_disp} {bounds}"
                )
    
    # Add file-level summary if available
    if "file_metrics" in codebase_metrics and detailed:
        worst_files = []
        for file_metric in codebase_metrics["file_metrics"]:
            if "overall_code_health" in file_metric and "filepath" in file_metric:
                worst_files.append((
                    file_metric["filepath"], 
                    file_metric["overall_code_health"]
                ))
        
        if worst_files:
            # Sort by health score (lowest first)
            worst_files.sort(key=lambda x: x[1])
            summary_lines.append("\nFILES NEEDING MOST ATTENTION:")
            for filepath, health in worst_files[:5]:  # Show top 5 worst files
                health_percent = health * 100
                summary_lines.append(f"  • {filepath}: {health_percent:.1f}% health score")
    
    return "\n".join(summary_lines)

def analyze_and_display(
    directory: str = ".",
    language: Optional[str] = None,
    output_dir: Optional[str] = None,
    output_path: Optional[str] = None,
    detailed: bool = False
) -> str:
    """
    Analyze a codebase and return a human-readable summary of the results.
    
    Args:
        directory: Root directory to search for files
        language: Optional filter to only analyze files of a specific language
        output_dir: Optional directory to write individual file analysis results
        output_path: Optional path to write summary to disk
        detailed: Whether to show detailed metrics information
        
    Returns:
        String containing the formatted summary
    """
    results, errors = analyze_files(
        directory=directory,
        language=language,
        output_dir=output_dir,
        max_workers=settings.MAX_WORKERS
    )
    
    summary = create_analysis_summary(
        results=results,
        errors=errors,
        output_path=output_path
    )
    
    return display_metrics_summary(summary.codebase_metrics, detailed)
