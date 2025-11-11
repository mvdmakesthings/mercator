"""
Protocol definitions for the metrics system.

This module defines the interfaces that all metric extractors must implement,
enabling a consistent, type-safe plugin architecture.
"""

from typing import Any, Dict, List, Optional, Protocol, runtime_checkable

from code_analysis.models import ClassInfo, FunctionInfo


@runtime_checkable
class MetricExtractor(Protocol):
    """
    Protocol defining the interface for metric extractors.

    All metric extractors must implement this protocol to be compatible
    with the metrics pipeline. The protocol ensures type safety and
    enables dependency resolution.

    Attributes:
        name: Unique identifier for this metric extractor
        depends_on: List of metric names that must be calculated before this one

    Example:
        >>> class MyMetricExtractor:
        ...     name = "my_metric"
        ...     depends_on = ["loc"]
        ...
        ...     def extract(self, code, classes, functions, ast_root, context):
        ...         loc = context.get("loc", 0) if context else 0
        ...         return {"my_metric": loc * 2}
    """

    name: str
    depends_on: List[str]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Extract metrics from the provided code and analysis results.

        This method is called by the metrics pipeline to calculate metrics.
        Extractors can access pre-calculated metrics from the context dict
        to satisfy dependencies.

        Args:
            code: Source code string
            classes: List of extracted class information
            functions: List of extracted function/method information
            ast_root: Optional AST root node from Tree-sitter parser
            context: Optional dict containing previously calculated metrics.
                     Use this to access metrics listed in depends_on.

        Returns:
            Dictionary mapping metric names to their calculated values.
            Keys should be metric names as strings, values should be numeric.

        Raises:
            MetricCalculationError: If metric calculation fails

        Example:
            >>> extractor = CyclomaticComplexityExtractor()
            >>> result = extractor.extract(code, classes, functions)
            >>> print(result)
            {'cyclomatic_complexity': 5, 'max_cyclomatic_complexity': 8}
        """
        pass


class MetricAggregator(Protocol):
    """
    Protocol for aggregating file-level metrics to codebase-level metrics.

    Aggregators take a list of file-level metric dictionaries and compute
    summary statistics across the entire codebase.
    """

    def aggregate(
        self,
        file_metrics: List[Dict[str, Any]],
        metric_name: str,
    ) -> Dict[str, Any]:
        """
        Aggregate a specific metric across all files.

        Args:
            file_metrics: List of metric dicts from all files
            metric_name: Name of the metric to aggregate

        Returns:
            Dictionary with aggregated values (e.g., sum, avg, max, min, etc.)

        Example:
            >>> aggregator = SumAggregator()
            >>> result = aggregator.aggregate(file_metrics, "loc")
            >>> print(result)
            {'total_loc': 1000, 'avg_loc': 100, 'max_loc': 250}
        """
        pass
