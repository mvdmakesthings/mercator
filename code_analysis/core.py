"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
import json
import logging
import os
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple, Union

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


class AnalysisError(Exception):
    """Base exception for analysis-related errors."""
    pass


class FileAnalysisError(AnalysisError):
    """Exception raised when analysis of a specific file fails."""
    def __init__(self, filepath: str, error: Exception):
        self.filepath = filepath
        self.original_error = error
        super().__init__(f"Failed to analyze {filepath}: {str(error)}")


def analyze_file(
    filepath: Union[str, Path],
    output_dir: Optional[Union[str, Path]] = None,
    use_streaming: bool = True
) -> Optional[FileAnalysisResult]:
    """
    Analyze a single file using the appropriate analyzer.

    Args:
        filepath: Path to the file to analyze
        output_dir: Optional directory to write individual file analysis results
        use_streaming: Whether to use streaming I/O for large files

    Returns:
        FileAnalysisResult object or None if analysis fails

    Raises:
        FileAnalysisError: If there's an error during file analysis
        ValueError: If filepath is empty or None
        TypeError: If filepath is not a string or Path
    """
    if not isinstance(filepath, (str, Path)):
        raise TypeError("filepath must be a string or Path object")
    if not filepath:
        raise ValueError("filepath cannot be empty")

    filepath_str = str(filepath)
    language = detect_language(filepath_str)
    analyzer_cls = AnalyzerRegistry.get_analyzer(language)
    if analyzer_cls is None:
        logging.error(
            "No analyzer registered for language: %s (%s)", language, filepath_str
        )
        return None

    try:
        if (
            use_streaming and os.path.getsize(filepath_str) > 1024 * 1024
        ):  # Use streaming for files > 1MB
            def process_content(content: str) -> FileAnalysisResult:
                analyzer = analyzer_cls(filepath_str, content)
                return analyzer.analyze()

            result = stream_process_file(filepath_str, process_content)
        else:
            with open(filepath_str, "r", encoding="utf-8") as f:
                code = f.read()
            analyzer = analyzer_cls(filepath_str, code)
            result = analyzer.analyze()

        # Persist result to disk if output directory is specified
        if output_dir:
            output_dir = Path(output_dir)
            try:
                output_dir.mkdir(parents=True, exist_ok=True)
                output_file = output_dir / f"{Path(filepath_str).name}.json"
                with open(output_file, "w", encoding="utf-8") as out_f:
                    json.dump(result.model_dump(), out_f, indent=2)
            except OSError as e:
                raise  # Re-raise OSError for mkdir failures
        return result
    except (OSError, UnicodeDecodeError, TypeError) as e:
        if isinstance(e, OSError) and output_dir and str(e).startswith("[Errno 30]"):
            raise  # Re-raise read-only filesystem OSError
        error_msg = f"Failed to analyze {filepath_str}: {e}\n{traceback.format_exc()}"
        logging.error(error_msg)
        raise FileAnalysisError(filepath_str, e) from e


def analyze_files(
    directory: Union[str, Path] = ".",
    language: Optional[str] = None,
    output_dir: Optional[Union[str, Path]] = None,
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

    Raises:
        ValueError: If directory is empty or None, or if max_workers/chunk_size is invalid
        TypeError: If directory is not a string or Path
        OSError: If directory does not exist or is not accessible
    """
    if not isinstance(directory, (str, Path)):
        raise TypeError("directory must be a string or Path object")
    if not directory:
        raise ValueError("directory cannot be empty")
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1")
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    directory = Path(directory)
    if not directory.exists():
        raise OSError(f"Directory does not exist: {directory}")
    if not directory.is_dir():
        raise OSError(f"Not a directory: {directory}")

    results: List[FileAnalysisResult] = []
    errors: List[str] = []
    patterns = list(get_glob_patterns())  # Convert tuple to list

    # Estimate total repository size for progress reporting
    file_count, _ = estimate_repository_size(str(directory))
    completed_files = 0

    # Process files in chunks to reduce memory usage for large repositories
    for file_chunk in chunked_file_list(str(directory), patterns, chunk_size=chunk_size):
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
                except FileAnalysisError as e:
                    logging.error("Analysis error: %s", e)
                    errors.append(str(e))
                except Exception as e:
                    logging.error("Unexpected error analyzing %s: %s", futures[future], e)
                    errors.append(f"Unexpected error in {futures[future]}: {e}")

                # Update progress
                completed_files += 1
                if progress_callback:
                    try:
                        progress_callback(completed_files, file_count)
                    except Exception as e:
                        logging.warning("Progress callback failed: %s", e)

    return results, errors


def create_analysis_summary(
    results: List[FileAnalysisResult],
    errors: List[str],
    output_path: Optional[Union[str, Path]] = None,
) -> AnalysisSummary:
    """
    Create an AnalysisSummary object from analysis results and optionally write to disk.
    Includes aggregated codebase-level metrics.

    Args:
        results: List of FileAnalysisResult objects
        errors: List of error messages
        output_path: Optional path to write summary to disk

    Returns:
        AnalysisSummary object

    Raises:
        ValueError: If results is None
        TypeError: If output_path is not a string or Path
        OSError: If output directory cannot be created
    """
    if results is None:
        raise ValueError("results cannot be None")

    # Extract metrics from each file analysis result for aggregation
    file_metrics_list: List[Dict] = []
    for result in results:
        if hasattr(result, "metrics") and result.metrics:
            file_metrics = result.metrics.copy()
            file_metrics["filepath"] = result.filepath
            file_metrics_list.append(file_metrics)

    # Calculate codebase-level metrics if there are file metrics
    codebase_metrics = {}
    errors_out = list(errors)  # Make a copy of errors list
    if file_metrics_list:
        try:
            codebase_metrics = calculate_codebase_metrics(file_metrics_list)
        except Exception as e:
            error_msg = "Failed to calculate codebase metrics: " + str(e)
            errors_out.append(error_msg)
            # Create empty metrics result to avoid None
            codebase_metrics = {}

    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors_out),
        errors=errors_out,
        results=results,
        codebase_metrics=codebase_metrics,
    )

    if output_path:
        if not isinstance(output_path, (str, Path)):
            raise TypeError("output_path must be a string or Path object")

        output_path = Path(output_path)
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(summary.model_dump(), f, indent=2)
            logging.info("Analysis complete. Summary written to %s", output_path)
        except OSError as e:
            raise OSError(f"Failed to write summary to {output_path}: {e}") from e

    return summary


def analyze_and_display(
    directory: Union[str, Path] = ".",
    language: Optional[str] = None,
    output_dir: Optional[Union[str, Path]] = None,
    output_path: Optional[Union[str, Path]] = None,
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

    Raises:
        ValueError: If directory is empty or None
        TypeError: If directory is not a string or Path
        OSError: If directory does not exist or is not accessible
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
