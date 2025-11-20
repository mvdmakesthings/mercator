"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""

from __future__ import annotations

import json
import logging
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Tuple, Union

from code_analysis.config import AnalysisConfig
from code_analysis.exceptions import (
    AnalyzerError,
    ConfigurationError,
    FileAnalysisError,
)
from code_analysis.language_detection import detect_language, get_glob_patterns
from code_analysis.metrics.aggregator import MetricsAggregator
from code_analysis.models import AnalysisSummary, FileAnalysisResult
from code_analysis.analyzers.registry import AnalyzerRegistry
from code_analysis.utils.progress import ProgressReporter, create_progress_reporter
from code_analysis.utils.streaming import (
    chunked_file_list,
    estimate_repository_size,
    stream_process_file,
)
from code_analysis.utils.validation import (
    FileSizeError,
    PathSecurityError,
    enforce_file_size_limit,
    validate_path_security,
)
from code_analysis.reporting.metrics_summary import display_metrics_summary
from code_analysis.utils.gitignore import parse_gitignore, is_ignored
from code_analysis.source_detection import SourceFilter
from code_analysis.source_config import load_or_create_config as load_source_config


class AnalyzerInterface(Protocol):
    """Protocol defining the interface for code analyzers."""
    def analyze(self) -> FileAnalysisResult:
        """Analyze code and return results."""
        ...


@dataclass
class AnalysisContext:
    """Context object for code analysis operations."""
    config: AnalysisConfig
    progress_reporter: Optional[ProgressReporter] = None
    source_filter: Optional[SourceFilter] = None

    @classmethod
    def create(
        cls,
        max_workers: int = 4,
        chunk_size: int = 100,
        language: Optional[str] = None,
        output_dir: Optional[Union[str, Path]] = None,
        output_path: Optional[Union[str, Path]] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        use_streaming: bool = True,
        detailed_output: bool = False,
        skip_dependencies: bool = False,
        source_only: bool = True,
        source_filter_preset: str = 'balanced',
        source_config_path: Optional[Union[str, Path]] = None,
        show_filters: bool = False,
    ) -> "AnalysisContext":
        """Create an analysis context with the given configuration.

        Args:
            max_workers: Number of parallel analysis workers
            chunk_size: Number of files to process in each chunk
            language: Optional filter to only analyze files of a specific language
            output_dir: Optional directory to write individual file analysis results
            output_path: Optional path to write summary to disk
            progress_callback: Optional callback function for reporting progress
            use_streaming: Whether to use streaming I/O for large files
            detailed_output: Whether to show detailed metrics information
            skip_dependencies: Whether to skip dependency health analysis
            source_only: Enable source-only filtering (exclude tests, infrastructure, etc.)
            source_filter_preset: Preset mode for source filtering ('strict', 'balanced', 'permissive')
            source_config_path: Path to .mercatorrc.json configuration file
            show_filters: Show what would be filtered without actually filtering

        Returns:
            AnalysisContext instance

        Raises:
            ConfigurationError: If configuration values are invalid
        """
        try:
            config = AnalysisConfig(
                max_workers=max_workers,
                chunk_size=chunk_size,
                language=language,
                output_dir=str(output_dir) if output_dir else None,
                output_path=str(output_path) if output_path else None,
                use_streaming=use_streaming,
                detailed_output=detailed_output,
                skip_dependencies=skip_dependencies,
                source_only=source_only,
                source_filter_preset=source_filter_preset,
                source_config_path=str(source_config_path) if source_config_path else None,
                show_filters=show_filters,
            )

            # Create source filter if enabled
            source_filter = None
            if source_only or source_config_path or show_filters:
                filter_config = load_source_config(
                    config_path=Path(source_config_path) if source_config_path else None,
                    enabled=source_only or show_filters,
                    preset=source_filter_preset,
                )
                source_filter = SourceFilter(filter_config)

            return cls(
                config=config,
                progress_reporter=create_progress_reporter(progress_callback),
                source_filter=source_filter,
            )
        except ValueError as e:
            raise ConfigurationError(str(e)) from e


def analyze_file(
    filepath: Union[str, Path],
    context: AnalysisContext,
) -> Optional[FileAnalysisResult]:
    """
    Analyze a single file using the appropriate analyzer.

    Args:
        filepath: Path to the file to analyze
        context: Analysis context containing configuration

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

    # Security validation: validate path and enforce file size limit
    try:
        # Convert to Path for validation
        filepath_path = Path(filepath)

        # Validate path security (prevents path traversal attacks)
        validated_path = validate_path_security(filepath_path)

        # Enforce absolute maximum file size (100MB)
        # This prevents resource exhaustion from extremely large files
        file_size = enforce_file_size_limit(validated_path, max_size=100 * 1024 * 1024)

        # Use validated path going forward
        filepath_str = str(validated_path)

    except PathSecurityError as e:
        error_msg = f"Path security validation failed for {filepath}: {e}"
        logging.error(error_msg)
        raise FileAnalysisError(str(filepath), e) from e
    except FileSizeError as e:
        error_msg = f"File size validation failed for {filepath}: {e}"
        logging.error(error_msg)
        raise FileAnalysisError(str(filepath), e) from e
    except FileNotFoundError as e:
        error_msg = f"File not found during validation: {filepath}: {e}"
        logging.error(error_msg)
        raise FileAnalysisError(str(filepath), e) from e

    language = detect_language(filepath_str)
    analyzer_cls = AnalyzerRegistry.get_analyzer(language)
    if analyzer_cls is None:
        logging.error(
            "No analyzer registered for language: %s (%s)", language, filepath_str
        )
        return None

    try:
        # Use the validated file_size for streaming decision
        # Import AnalyzerConfig from analyzers.base
        from code_analysis.analyzers.base import AnalyzerConfig

        # Create analyzer config with skip_dependencies from context
        analyzer_config = AnalyzerConfig(skip_dependencies=context.config.skip_dependencies)

        if (
            context.config.use_streaming
            and file_size > context.config.streaming_threshold
        ):
            def process_content(content: str) -> FileAnalysisResult:
                analyzer = analyzer_cls(filepath_str, content, analyzer_config)
                analysis_result: FileAnalysisResult = analyzer.analyze()
                return analysis_result

            result: FileAnalysisResult = stream_process_file(filepath_str, process_content)
        else:
            with open(filepath_str, "r", encoding="utf-8") as f:
                code = f.read()
            if not code.strip():
                # Handle empty files by returning a basic analysis result
                return FileAnalysisResult(
                    filepath=filepath_str,
                    language=detect_language(filepath_str),
                    classes=[],
                    functions=[],
                    dependencies=[],
                    metrics={},
                    code_smells=[],
                    errors=[],
                )
            analyzer = analyzer_cls(filepath_str, code, analyzer_config)
            result = analyzer.analyze()

        # Persist result to disk if output directory is specified
        if context.config.output_dir:
            output_dir = Path(context.config.output_dir)
            try:
                output_dir.mkdir(parents=True, exist_ok=True)
                output_file = output_dir / f"{Path(filepath_str).name}.json"
                with open(output_file, "w", encoding="utf-8") as out_f:
                    json.dump(result.model_dump(), out_f, indent=2)
            except OSError as e:
                raise  # Re-raise OSError for mkdir failures
        return result
    except (OSError, UnicodeDecodeError, TypeError) as e:
        if isinstance(e, OSError) and context.config.output_dir and str(e).startswith("[Errno 30]"):
            raise  # Re-raise read-only filesystem OSError
        error_msg = f"Failed to analyze {filepath_str}: {e}\n{traceback.format_exc()}"
        logging.error(error_msg)
        raise FileAnalysisError(filepath_str, e) from e


def analyze_files(
    directory: Union[str, Path] = ".",
    context: Optional[AnalysisContext] = None,
) -> Tuple[List[FileAnalysisResult], List[str]]:
    """
    Analyze all supported files in the given directory.

    Args:
        directory: Root directory to search for files
        context: Optional analysis context with configuration

    Returns:
        Tuple containing (list of FileAnalysisResult objects, list of error messages)

    Raises:
        ValueError: If directory is empty or None
        TypeError: If directory is not a string or Path
        OSError: If directory does not exist or is not accessible
        ConfigurationError: If context is invalid
    """
    if not isinstance(directory, (str, Path)):
        raise TypeError("directory must be a string or Path object")
    if not directory:
        raise ValueError("directory cannot be empty")

    # Create default context if none provided
    if context is None:
        context = AnalysisContext.create()

    directory = Path(directory)
    if not directory.exists():
        raise OSError(f"Directory does not exist: {directory}")
    if not directory.is_dir():
        raise OSError(f"Not a directory: {directory}")

    results: List[FileAnalysisResult] = []
    errors: List[str] = []
    patterns = list(get_glob_patterns())

    # Load .gitignore patterns
    gitignore_path = directory / ".gitignore"
    ignore_patterns = parse_gitignore(str(gitignore_path))

    # Estimate total repository size for progress reporting
    file_count, _ = estimate_repository_size(str(directory))
    completed_files = 0

    # Show filter summary if requested
    if context.source_filter and context.config.show_filters:
        context.source_filter.print_filter_summary(directory, context.config.language)
        return [], []  # Don't actually analyze if just showing filters

    # Process files in chunks to reduce memory usage for large repositories
    for file_chunk in chunked_file_list(
        str(directory), patterns, chunk_size=context.config.chunk_size
    ):
        # Only keep files for which an analyzer is registered and not ignored
        files = [
            f
            for f in file_chunk
            if AnalyzerRegistry.get_analyzer(detect_language(f)) is not None
            and not is_ignored(f, ignore_patterns, str(directory))
        ]
        if context.config.language:
            files = [f for f in files if detect_language(f) == context.config.language]

        # Apply source filtering if enabled
        if context.source_filter:
            file_paths = [Path(f) for f in files]
            filtered_paths = context.source_filter.filter_paths(
                file_paths, directory, context.config.language
            )
            files = [str(p) for p in filtered_paths]

        with ThreadPoolExecutor(max_workers=context.config.max_workers) as executor:
            futures = {executor.submit(analyze_file, f, context): f for f in files}
            for future in as_completed(futures):
                try:
                    result = future.result()
                    if result:
                        results.append(result)
                    else:
                        errors.append(f"Analysis failed for {futures[future]}")
                except FileAnalysisError as e:
                    logging.error("File analysis error for %s: %s", e.filepath, e, exc_info=True)
                    errors.append(str(e))
                except AnalyzerError as e:
                    # Catch analyzer-specific errors (parsing, extraction, etc.)
                    filepath = futures[future]
                    logging.error("Analyzer error for %s: %s", filepath, e, exc_info=True)
                    errors.append(f"Analyzer error in {filepath}: {e}")
                except (OSError, MemoryError, RuntimeError) as e:
                    # JUSTIFICATION: Catching specific file analysis errors for batch resilience.
                    # One file failure shouldn't crash the entire analysis run.
                    # - OSError: File I/O issues (permissions, disk full, encoding)
                    # - MemoryError: Large file processing exhausts memory
                    # - RuntimeError: Unexpected runtime conditions in analysis
                    filepath = futures[future]
                    logging.error("Unexpected error analyzing %s: %s", filepath, e, exc_info=True)
                    errors.append(f"Unexpected error in {filepath}: {e}")

                # Update progress
                completed_files += 1
                if context.progress_reporter:
                    context.progress_reporter.update(completed_files, file_count)

    return results, errors


def create_analysis_summary(
    results: List[FileAnalysisResult],
    errors: List[str],
    context: Optional[AnalysisContext] = None,
) -> AnalysisSummary:
    """
    Create an AnalysisSummary object from analysis results and optionally write to disk.
    Includes aggregated codebase-level metrics.

    Args:
        results: List of FileAnalysisResult objects
        errors: List of error messages
        context: Optional analysis context with configuration

    Returns:
        AnalysisSummary object

    Raises:
        ValueError: If results is None
        ConfigurationError: If context configuration is invalid
        OSError: If output directory cannot be created
    """
    if results is None:
        raise ValueError("results cannot be None")

    # Create default context if none provided
    if context is None:
        context = AnalysisContext.create()

    # Extract metrics from each file analysis result for aggregation
    file_metrics_list: List[Dict] = []
    logging.debug("Creating file metrics list for %d results", len(results))
    for result in results:
        if hasattr(result, "metrics") and result.metrics:
            file_metrics = result.metrics.copy()
            file_metrics["filepath"] = result.filepath
            file_metrics_list.append(file_metrics)
    logging.debug("Finished creating metrics list with %d entries", len(file_metrics_list))

    # Calculate codebase-level metrics if there are file metrics
    codebase_metrics = {}
    if file_metrics_list:
        try:
            logging.debug("Attempting to calculate metrics with list: %s", file_metrics_list)
            aggregator = MetricsAggregator()
            aggregation_result = aggregator.aggregate(file_metrics_list)
            codebase_metrics = aggregation_result['metrics']
            logging.debug("Successfully calculated codebase metrics")
        except (KeyError, ValueError, TypeError, AttributeError) as e:
            # JUSTIFICATION: Catching specific metric calculation errors for graceful degradation.
            # Metrics calculation can fail due to missing data (KeyError), invalid values (ValueError),
            # type mismatches (TypeError), or missing attributes (AttributeError).
            # Analysis should continue with empty metrics rather than failing entirely.
            error_msg = f"Failed to calculate codebase metrics: {str(e)}"
            logging.error(
                "Error in metric calculation: %s\nMetrics list was: %s",
                str(e),
                file_metrics_list,
                exc_info=True,
            )
            # Append the error to the passed in errors list
            errors.append(error_msg)
            # Create empty metrics result to avoid None
            codebase_metrics = {}

    # Get exclusion summary from source filter if available
    exclusion_data = {}
    if context.source_filter:
        exclusion_data = context.source_filter.get_exclusion_summary()

    summary = AnalysisSummary(
        analyzed_files=len(results),
        failed_files=len(errors),
        errors=errors,
        results=results,
        codebase_metrics=codebase_metrics,
        total_files_excluded=exclusion_data.get('total_excluded', 0),
        excluded_directories=exclusion_data.get('excluded_by_dir', {}),
        filtering_enabled=exclusion_data.get('filtering_enabled', False),
        filtering_preset=exclusion_data.get('preset', 'balanced'),
    )

    if context.config.output_path:
        try:
            output_path = Path(context.config.output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(summary.model_dump(), f, indent=2)
            logging.info("Analysis complete. Summary written to %s", output_path)
        except OSError as e:
            raise OSError(f"Failed to write summary to {context.config.output_path}: {e}") from e

    return summary


def analyze_and_display(
    directory: Union[str, Path] = ".",
    context: Optional[AnalysisContext] = None,
) -> str:
    """
    Analyze a codebase and return a human-readable summary of the results.

    Args:
        directory: Root directory to search for files
        context: Optional analysis context with configuration

    Returns:
        String containing the formatted summary

    Raises:
        ValueError: If directory is empty or None
        TypeError: If directory is not a string or Path
        OSError: If directory does not exist or is not accessible
        ConfigurationError: If context configuration is invalid
    """
    # Create default context if none provided
    if context is None:
        context = AnalysisContext.create()

    results, errors = analyze_files(directory=directory, context=context)
    summary = create_analysis_summary(results=results, errors=errors, context=context)
    return display_metrics_summary(summary.codebase_metrics, context.config.detailed_output)
