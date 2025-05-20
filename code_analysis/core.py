"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
import json
import logging
import os
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, List, Optional, Tuple

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_codebase_metrics,
)
from code_analysis.language_detection import detect_language, get_glob_patterns
from code_analysis.models import AnalysisSummary, FileAnalysisResult
from code_analysis.registry import AnalyzerRegistry
from code_analysis.utils.streaming import (
    chunked_file_list,
    estimate_repository_size,
    stream_process_file,
)
from code_analysis.metrics_summary import display_metrics_summary


def analyze_file(
    filepath: str, output_dir: Optional[str] = None, use_streaming: bool = True
) -> Optional[FileAnalysisResult]:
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
        logging.error(
            "No analyzer registered for language: %s (%s)", language, filepath
        )
        return None

    # Create a new analyzer for each file instead of pooling complete analyzers
    # This avoids issues with required constructor parameters
    try:
        if (
            use_streaming and os.path.getsize(filepath) > 1024 * 1024
        ):  # Use streaming for files > 1MB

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
        logging.error(
            "Failed to analyze %s: %s\n%s", filepath, e, traceback.format_exc()
        )
        return None


def analyze_files(
    directory: str = ".",
    language: Optional[str] = None,
    output_dir: Optional[str] = None,
    max_workers: int = 4,
    chunk_size: int = 100,
    progress_callback: Optional[Callable[[int, int], None]] = None,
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
    patterns = get_glob_patterns()

    # Estimate total repository size for progress reporting
    file_count, _ = estimate_repository_size(directory)
    completed_files = 0

    # Process files in chunks to reduce memory usage for large repositories
    for file_chunk in chunked_file_list(directory, patterns, chunk_size=chunk_size):
        # Only keep files for which an analyzer is registered
        files = [
            f
            for f in file_chunk
            if AnalyzerRegistry.get_analyzer(detect_language(f)) is not None
        ]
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
        if hasattr(result, "metrics") and result.metrics:
            file_metrics = result.metrics.copy()
            file_metrics["filepath"] = result.filepath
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
        codebase_metrics=codebase_metrics,
    )

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summary.model_dump(), f, indent=2)
        logging.info("Analysis complete. Summary written to %s", output_path)

    return summary


def analyze_and_display(
    directory: str = ".",
    language: Optional[str] = None,
    output_dir: Optional[str] = None,
    output_path: Optional[str] = None,
    detailed: bool = False,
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
    )
    summary = create_analysis_summary(
        results=results, errors=errors, output_path=output_path
    )
    return display_metrics_summary(summary.codebase_metrics, detailed)
