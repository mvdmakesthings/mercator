"""
Metrics Pipeline Orchestrator.

This module provides the main interface for calculating metrics.
It orchestrates the entire metrics calculation process including:
- Dependency resolution
- Extractor execution
- Context management
- Error handling
- Evaluation

The pipeline is the primary entry point for metrics calculation
from analyzers and other components.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from code_analysis.exceptions import ExtractorError
from code_analysis.metrics.config import get_config_loader
from code_analysis.metrics.evaluator import MetricEvaluator
from code_analysis.metrics.models import (
    CodebaseMetricsResult,
    FileMetricsResult,
    MetricCalculationError,
)
from code_analysis.metrics.registry import MetricsRegistry
from code_analysis.models import ClassInfo, FunctionInfo

logger = logging.getLogger(__name__)

# Try to import find_project_root from git_utils (Track 1 dependency)
# If not available, use fallback implementation
try:
    from code_analysis.utils.git_utils import find_project_root
except ImportError:
    logger.debug("git_utils not available, using fallback for project_root")

    def find_project_root(filepath: str) -> str:
        """
        Fallback implementation for finding project root.

        This is a temporary implementation until Track 1 git_utils is available.
        Simply returns the parent directory of the file.

        Args:
            filepath: Path to the file

        Returns:
            Parent directory path
        """
        try:
            path = Path(filepath).resolve()
            if path.is_file():
                return str(path.parent)
            return str(path)
        except (OSError, ValueError, RuntimeError) as e:
            # Specific exceptions from Path operations:
            # - OSError: File system errors (permissions, invalid paths, I/O errors)
            # - ValueError: Invalid path strings or path components
            # - RuntimeError: Symlink loops or other resolution failures
            # Fallback to ensure analysis continues with basic path
            logger.debug(f"Failed to resolve path {filepath}: {e}")
            return filepath if filepath else "."


class MetricsPipeline:
    """
    Orchestrates metric calculation for files and codebases.

    The pipeline:
    1. Resolves metric calculation order based on dependencies
    2. Executes extractors in correct sequence
    3. Manages context passing between dependent metrics
    4. Evaluates results against thresholds
    5. Handles errors gracefully

    Example:
        >>> from code_analysis.metrics import MetricsPipeline
        >>> pipeline = MetricsPipeline()
        >>> result = pipeline.calculate_file_metrics(code, classes, functions)
        >>> print(result.metrics['cyclomatic_complexity'])
        5
    """

    def __init__(self) -> None:
        """Initialize the metrics pipeline."""
        self.config_loader = get_config_loader()
        self.evaluator = MetricEvaluator()

    def calculate_file_metrics(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        filepath: str = "",
        skip_dependencies: bool = False,
    ) -> FileMetricsResult:
        """
        Calculate all metrics for a single file.

        This is the main entry point for file-level metrics calculation.
        It orchestrates the entire process from extraction to evaluation.

        Args:
            code: Source code string
            classes: List of extracted class information
            functions: List of extracted function information
            ast_root: Optional AST root node from Tree-sitter
            filepath: Optional file path for context
            skip_dependencies: Whether to skip dependency health analysis

        Returns:
            FileMetricsResult containing metrics, evaluations, and any errors

        Example:
            >>> pipeline = MetricsPipeline()
            >>> result = pipeline.calculate_file_metrics(
            ...     code="def foo(): pass",
            ...     classes=[],
            ...     functions=[FunctionInfo(name="foo", ...)],
            ...     filepath="example.py"
            ... )
            >>> print(result.metrics)
            {'loc': 1, 'sloc': 1, ...}
        """
        metrics: Dict[str, Any] = {}
        errors: List[str] = []

        # Initialize context with file_path and project_root
        project_root = None
        if filepath:
            try:
                project_root = find_project_root(filepath)
            except (OSError, ValueError, RuntimeError) as e:
                # Specific exceptions from find_project_root and Path operations:
                # - OSError: File system errors (permissions, I/O errors)
                # - ValueError: Invalid path strings
                # - RuntimeError: Path resolution failures (symlink loops)
                # Analysis continues with None project_root - metrics will use defaults
                logger.debug(f"Failed to find project root for {filepath}: {e}")
                project_root = None

        # Detect language from filepath for language-specific extractors
        from code_analysis.language_detection import detect_language
        language = detect_language(filepath) if filepath else "unknown"

        context: Dict[str, Any] = {
            "file_path": filepath,
            "project_root": project_root,
            "language": language,
        }

        # Get all registered extractors
        extractors = MetricsRegistry.get_all()

        # Skip dependency_health extractor if requested
        if skip_dependencies:
            extractors = [e for e in extractors if e.name != "dependency_health"]

        if not extractors:
            logger.warning("No metric extractors registered")
            return FileMetricsResult(
                filepath=filepath,
                metrics={},
                evaluations=[],
                errors=["No metric extractors registered"],
            )

        # Resolve calculation order
        try:
            extractor_names = [e.name for e in extractors]
            ordered_names = MetricsRegistry.resolve_order(extractor_names)
        except ValueError as e:
            error_msg = f"Failed to resolve metric dependencies: {e}"
            logger.error(error_msg)
            return FileMetricsResult(
                filepath=filepath,
                metrics={},
                evaluations=[],
                errors=[error_msg],
            )

        # Execute extractors in dependency order
        for name in ordered_names:
            extractor = MetricsRegistry.get(name)

            if extractor is None:
                logger.warning(f"Extractor not found: {name}")
                continue

            try:
                # Execute extractor with context from previous extractors
                try:
                    result = extractor.extract(
                        code=code,
                        classes=classes,
                        functions=functions,
                        ast_root=ast_root,
                        context=context.copy(),  # Pass copy to prevent mutation
                    )
                except (ValueError, TypeError, KeyError, AttributeError, ImportError) as e:
                    # Wrap specific exceptions in ExtractorError
                    # - ValueError: Invalid input/calculations
                    # - TypeError: Type mismatches in extractor logic
                    # - KeyError: Missing required keys in data structures
                    # - AttributeError: Missing attributes on objects
                    # - ImportError: Missing dependencies for specialized extractors
                    raise ExtractorError(str(e), metric_name=name) from e

                # Merge results into metrics and context
                if isinstance(result, dict):
                    metrics.update(result)
                    context.update(result)
                else:
                    logger.warning(
                        f"Extractor {name} returned non-dict result: {type(result)}"
                    )

                logger.debug(f"Successfully extracted metrics from {name}")

            except MetricCalculationError as e:
                error_msg = f"Metric calculation error in {e.metric_name}: {str(e)}"
                logger.error(error_msg, exc_info=True)
                errors.append(error_msg)

            except ExtractorError as e:
                # ExtractorError wraps known exceptions from extractors
                error_msg = str(e)
                logger.error(error_msg, exc_info=True)
                errors.append(error_msg)

            except Exception as e:
                # Catch remaining exceptions for plugin-style extractor architecture:
                # Extractors can be third-party or custom, so unexpected errors are possible.
                # Continue analysis with other extractors rather than failing completely.
                error_msg = f"Unexpected error in {name}: {str(e)}"
                logger.error(error_msg, exc_info=True)
                errors.append(error_msg)

        # Separate numeric and non-numeric metrics
        # Keep ALL metrics in results, but only evaluate numeric ones
        numeric_metrics = {}
        all_metrics = {}
        for k, v in metrics.items():
            if isinstance(v, (int, float)):
                numeric_metrics[k] = float(v)
                all_metrics[k] = float(v)
            else:
                # Preserve non-numeric metrics (e.g., per-class/per-method dicts)
                all_metrics[k] = v
                logger.debug(f"Metric '{k}' has non-numeric value and will be skipped for evaluation.")

        # Evaluate only numeric metrics against thresholds
        evaluations = []
        try:
            config = self.config_loader.load()
            evaluations = self.evaluator.evaluate_batch(
                metrics=numeric_metrics,  # Only pass numeric metrics
                configs=config.metrics,
            )
        except Exception as e:
            # Catching broad Exception here is intentional:
            # Evaluation can fail due to config issues, missing metrics, or calculation errors.
            # Continue analysis with empty evaluations rather than failing.
            error_msg = f"Failed to evaluate metrics: {str(e)}"
            logger.error(error_msg, exc_info=True)
            errors.append(error_msg)

        return FileMetricsResult(
            filepath=filepath,
            metrics=all_metrics,  # Return all metrics including dicts
            evaluations=evaluations,
            errors=errors,
        )

    def calculate_codebase_metrics(
        self,
        file_metrics: List[Dict[str, Any]],
    ) -> CodebaseMetricsResult:
        """
        Aggregate file-level metrics to codebase-level metrics.

        Takes a list of file-level metric dictionaries and computes
        summary statistics across the entire codebase.

        Args:
            file_metrics: List of metric dicts from all files.
                         Each dict should have 'filepath' and metric values.

        Returns:
            CodebaseMetricsResult with aggregated metrics and evaluations

        Example:
            >>> file_metrics = [
            ...     {'filepath': 'a.py', 'loc': 100, 'sloc': 80},
            ...     {'filepath': 'b.py', 'loc': 150, 'sloc': 120},
            ... ]
            >>> result = pipeline.calculate_codebase_metrics(file_metrics)
            >>> print(result.metrics['total_loc'])
            250
        """
        if not file_metrics:
            return CodebaseMetricsResult(
                total_files=0,
                metrics={},
                evaluations=[],
                distributions={},
                errors=[],
            )

        # Import aggregator here to avoid circular imports
        from code_analysis.metrics.aggregator import MetricsAggregator

        aggregator = MetricsAggregator()

        try:
            # Aggregate metrics
            aggregated = aggregator.aggregate(file_metrics)

            # Evaluate aggregated metrics
            config = self.config_loader.load()
            evaluations = self.evaluator.evaluate_batch(
                metrics=aggregated["metrics"],
                configs=config.metrics,
            )

            return CodebaseMetricsResult(
                total_files=len(file_metrics),
                metrics=aggregated["metrics"],
                evaluations=evaluations,
                distributions=aggregated.get("distributions", {}),
                errors=[],
            )

        except ExtractorError as e:
            # ExtractorError from aggregation or evaluation
            error_msg = f"Extractor error during aggregation: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return CodebaseMetricsResult(
                total_files=len(file_metrics),
                metrics={},
                evaluations=[],
                distributions={},
                errors=[error_msg],
            )

        except (ValueError, TypeError, KeyError, ZeroDivisionError, RuntimeError) as e:
            # Specific exceptions from aggregation and evaluation:
            # - ValueError: Invalid metric values or calculations
            # - TypeError: Type mismatches in aggregation logic
            # - KeyError: Missing expected metric keys
            # - ZeroDivisionError: Division by zero in calculations
            # - RuntimeError: General runtime errors during aggregation
            # Wrap in ExtractorError for consistency
            error_msg = f"Failed to aggregate metrics: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return CodebaseMetricsResult(
                total_files=len(file_metrics),
                metrics={},
                evaluations=[],
                distributions={},
                errors=[error_msg],
            )

        except Exception as e:
            # Catch remaining exceptions for robustness:
            # Config loading, evaluation, or unexpected aggregation errors.
            # Return empty result rather than crashing the entire analysis.
            error_msg = f"Unexpected error during aggregation: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return CodebaseMetricsResult(
                total_files=len(file_metrics),
                metrics={},
                evaluations=[],
                distributions={},
                errors=[error_msg],
            )

    def register_extractor(self, extractor: Any) -> None:
        """
        Register a new metric extractor with the pipeline.

        This is a convenience method that delegates to MetricsRegistry.

        Args:
            extractor: MetricExtractor instance to register
        """
        MetricsRegistry.register(extractor)
        logger.info(f"Registered metric extractor: {extractor.name}")

    def get_registered_metrics(self) -> List[str]:
        """
        Get names of all registered metrics.

        Returns:
            List of metric names
        """
        return MetricsRegistry.get_names()

    def validate_pipeline(self) -> List[str]:
        """
        Validate the pipeline configuration.

        Checks for:
        - Missing dependencies
        - Circular dependencies
        - Configuration issues

        Returns:
            List of warning messages (empty if no issues)
        """
        warnings = []

        # Validate registry
        registry_warnings = MetricsRegistry.validate_registry()
        warnings.extend(registry_warnings)

        # Validate configuration
        try:
            config = self.config_loader.load()
            if not config.metrics:
                warnings.append("No metrics configured in metricsConfig.json")
        except Exception as e:
            # Catching broad Exception here is intentional:
            # Config loading can fail in multiple ways (file not found, parse errors, validation errors).
            # Log the error with stack trace for debugging, but just warn the user.
            logger.error(f"Failed to load configuration: {e}", exc_info=True)
            warnings.append(f"Failed to load configuration: {e}")

        return warnings
