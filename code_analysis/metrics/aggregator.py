"""
Metrics Aggregator.

Aggregates file-level metrics into codebase-level summary statistics.
Handles different metric types (totals, averages, maxes, etc.) and
calculates statistical distributions.
"""

import json
import logging
import statistics
from typing import Any, Dict, List, Set

from code_analysis.exceptions import ExtractorError
from code_analysis.metrics.config import get_config_loader
from code_analysis.metrics.models import MetricDistribution

logger = logging.getLogger(__name__)


class MetricsAggregator:
    """
    Aggregates file-level metrics to codebase-level metrics.

    Applies different aggregation strategies based on metric type:
    - total: Sum across all files
    - average: Mean across files
    - percentage: Weighted average

    Also calculates statistical distributions (percentiles, std dev).

    Example:
        >>> aggregator = MetricsAggregator()
        >>> file_metrics = [
        ...     {'loc': 100, 'cyclomatic_complexity': 5},
        ...     {'loc': 200, 'cyclomatic_complexity': 10},
        ... ]
        >>> result = aggregator.aggregate(file_metrics)
        >>> print(result['metrics']['total_loc'])
        300
    """

    def __init__(self) -> None:
        """Initialize the aggregator."""
        self.config_loader = get_config_loader()

    def aggregate(
        self,
        file_metrics: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Aggregate file-level metrics to codebase-level.

        Args:
            file_metrics: List of metric dicts from all files

        Returns:
            Dictionary containing:
            - metrics: Aggregated metric values
            - distributions: Statistical distributions per metric

        Example:
            >>> file_metrics = [
            ...     {'loc': 100, 'sloc': 80},
            ...     {'loc': 200, 'sloc': 160},
            ... ]
            >>> result = aggregator.aggregate(file_metrics)
            >>> print(result['metrics']['total_loc'])
            300
        """
        if not file_metrics:
            return {"metrics": {}, "distributions": {}}

        # Load configuration to determine metric types
        try:
            config = self.config_loader.load()
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
            # Specific config loading exceptions:
            # - FileNotFoundError: Config file missing
            # - json.JSONDecodeError: Invalid JSON syntax
            # - ValueError: Validation errors in config structure
            # Graceful degradation: aggregation proceeds with default behavior
            logger.warning(f"Failed to load config, using defaults: {e}", exc_info=True)
            config = None
        except Exception as e:
            # Catch remaining exceptions for robustness:
            # Config loading can fail in unexpected ways (permissions, encoding, etc.)
            logger.warning(f"Unexpected config loading error, using defaults: {e}", exc_info=True)
            config = None

        # Collect all metric names
        all_metric_names: Set[str] = set()
        for file_dict in file_metrics:
            all_metric_names.update(
                k for k in file_dict.keys() if k != "filepath" and isinstance(file_dict[k], (int, float))
            )

        aggregated_metrics: Dict[str, float] = {}
        distributions: Dict[str, MetricDistribution] = {}

        # Aggregate each metric
        for metric_name in all_metric_names:
            # Collect values for this metric across all files
            values = [
                float(fm[metric_name])
                for fm in file_metrics
                if metric_name in fm and isinstance(fm[metric_name], (int, float))
            ]

            if not values:
                continue

            # Determine aggregation strategy
            metric_config = config.metrics.get(metric_name) if config else None
            metric_type = metric_config.type if metric_config else None

            # Aggregate based on type
            if metric_type == "average" or metric_name.startswith("avg_"):
                # Average metrics: take mean
                aggregated_metrics[metric_name] = statistics.mean(values)

            elif metric_type == "total" or metric_name in (
                "loc",
                "sloc",
                "blank_lines",
                "comment_lines",
                "total_lines",
            ):
                # Total metrics: sum
                aggregated_metrics[f"total_{metric_name}"] = sum(values)
                # Also include average for totals
                aggregated_metrics[f"avg_{metric_name}"] = statistics.mean(values)

            elif metric_type == "percentage" or metric_name.endswith("_ratio") or metric_name.endswith("_density"):
                # Percentage metrics: recalculate from aggregated totals
                # Cannot use simple mean - must recalculate from component totals
                aggregated_metrics[metric_name] = self._recalculate_percentage_metric(
                    metric_name, file_metrics, aggregated_metrics
                )

            elif metric_name.startswith("max_"):
                # Max metrics: take maximum
                aggregated_metrics[metric_name] = max(values)

            elif metric_name.startswith("min_"):
                # Min metrics: take minimum
                aggregated_metrics[metric_name] = min(values)

            else:
                # Default: provide both sum and average
                aggregated_metrics[f"total_{metric_name}"] = sum(values)
                aggregated_metrics[f"avg_{metric_name}"] = statistics.mean(values)
                aggregated_metrics[f"max_{metric_name}"] = max(values)
                aggregated_metrics[f"min_{metric_name}"] = min(values)

            # Calculate distribution statistics
            if len(values) > 1:
                try:
                    distributions[metric_name] = MetricDistribution(
                        metric_name=metric_name,
                        min=min(values),
                        max=max(values),
                        mean=statistics.mean(values),
                        median=statistics.median(values),
                        p75=self._percentile(values, 75),
                        p90=self._percentile(values, 90),
                        p95=self._percentile(values, 95),
                        std_dev=statistics.stdev(values) if len(values) > 1 else 0.0,
                    )
                except (statistics.StatisticsError, ValueError, ZeroDivisionError) as e:
                    # Specific exceptions from statistics calculations:
                    # - StatisticsError: Insufficient data or invalid statistical operations
                    # - ValueError: Invalid values in calculations
                    # - ZeroDivisionError: Division by zero in percentile calculations
                    # Log as warning and skip this distribution; continue with others
                    logger.warning(
                        f"Failed to calculate distribution for {metric_name}: {e}",
                        exc_info=True
                    )
                except ExtractorError as e:
                    # ExtractorError from distribution calculations
                    logger.warning(
                        f"Extractor error calculating distribution for {metric_name}: {e}",
                        exc_info=True
                    )
                except Exception as e:
                    # Catch remaining exceptions for robustness:
                    # Unexpected errors in distribution calculations shouldn't stop aggregation
                    logger.warning(
                        f"Unexpected error calculating distribution for {metric_name}: {e}",
                        exc_info=True
                    )

        return {
            "metrics": aggregated_metrics,
            "distributions": distributions,
        }

    def _percentile(self, values: List[float], percentile: float) -> float:
        """
        Calculate a percentile value.

        Args:
            values: List of values
            percentile: Percentile to calculate (0-100)

        Returns:
            Percentile value
        """
        if not values:
            return 0.0

        sorted_values = sorted(values)
        index = (percentile / 100.0) * (len(sorted_values) - 1)
        lower_index = int(index)
        upper_index = lower_index + 1

        if upper_index >= len(sorted_values):
            return sorted_values[-1]

        # Linear interpolation
        weight = index - lower_index
        return sorted_values[lower_index] * (1 - weight) + sorted_values[upper_index] * weight

    def _recalculate_percentage_metric(
        self,
        metric_name: str,
        file_metrics: List[Dict[str, Any]],
        aggregated_metrics: Dict[str, Any]
    ) -> float:
        """
        Recalculate percentage metrics from aggregated totals.

        Percentage metrics cannot be correctly averaged using simple mean.
        They must be recalculated from the sum of their component totals.

        Example:
            File A: 50% comment density (100 comments / 200 lines)
            File B: 0% comment density (0 comments / 100 lines)
            WRONG: (50% + 0%) / 2 = 25%
            CORRECT: (100 + 0) / (200 + 100) × 100 = 33.33%

        Args:
            metric_name: Name of the percentage metric
            file_metrics: List of file-level metrics
            aggregated_metrics: Already-aggregated totals

        Returns:
            Correctly calculated percentage value
        """
        # Map metric to its numerator and denominator totals
        percentage_formulas = {
            "comment_density": ("total_comment_lines", "total_total_lines"),
            "duplication_ratio": ("total_duplicated_lines", "total_loc"),  # Use loc, not sloc (counts all instances)
            "percent_dead_methods": ("total_dead_methods", "computed"),  # Special handling
            "documentation_coverage": ("total_documented_items", "total_total_items"),
            "sqale_debt_ratio": ("total_sqale_debt_minutes", "total_sqale_development_cost"),
            # Type coverage metrics
            "type_coverage_params": ("total_typed_parameters", "total_total_parameters"),
            "type_coverage_returns": ("total_typed_returns", "total_total_returns"),
            "type_coverage_overall": ("computed", "computed"),  # Special: combines params + returns
            # Additional percentage metrics will be added as component tracking is implemented
        }

        if metric_name not in percentage_formulas:
            # Fallback: use simple mean for unknown percentage metrics
            # (until we add proper tracking for their components)
            values = [
                float(fm[metric_name])
                for fm in file_metrics
                if metric_name in fm and isinstance(fm[metric_name], (int, float))
            ]
            logger.warning(
                f"Percentage metric '{metric_name}' not in formula map. "
                f"Using simple mean (may be inaccurate). "
                f"Add component tracking to extractor for accurate aggregation."
            )
            return statistics.mean(values) if values else 0.0

        numerator_key, denominator_key = percentage_formulas[metric_name]

        # Handle special cases with computed denominators
        if denominator_key == "computed":
            return self._handle_special_percentage(metric_name, file_metrics, aggregated_metrics)

        # Calculate totals directly from file_metrics
        # (Can't rely on aggregated_metrics since metrics are processed in arbitrary order)
        # Remove "total_" prefix to get the raw metric name (only remove first occurrence)
        numerator_metric = numerator_key.replace("total_", "", 1)
        denominator_metric = denominator_key.replace("total_", "", 1)

        # Sum the numerator and denominator across all files
        numerator = sum(
            float(fm.get(numerator_metric, 0))
            for fm in file_metrics
            if numerator_metric in fm and isinstance(fm[numerator_metric], (int, float))
        )
        denominator = sum(
            float(fm.get(denominator_metric, 0))
            for fm in file_metrics
            if denominator_metric in fm and isinstance(fm[denominator_metric], (int, float))
        )

        if denominator == 0:
            return 0.0

        result = (numerator / denominator) * 100

        # Cap at 100% as safety check for percentage metrics
        # (Most percentages should be 0-100%, except debt_ratio which can exceed 100%)
        if result > 100 and metric_name != "sqale_debt_ratio":
            logger.warning(
                f"Percentage metric '{metric_name}' exceeded 100% ({result:.2f}%). "
                f"Capping at 100%. This may indicate an issue with the metric calculation."
            )
            return 100.0

        return result

    def _handle_special_percentage(
        self,
        metric_name: str,
        file_metrics: List[Dict[str, Any]],
        aggregated_metrics: Dict[str, Any]
    ) -> float:
        """
        Handle percentage metrics with computed denominators.

        Some percentage metrics don't have simple numerator/denominator pairs.
        This method handles special cases like percent_dead_methods where the
        denominator must be computed from call graph data.

        Args:
            metric_name: Name of the percentage metric
            file_metrics: List of file-level metrics
            aggregated_metrics: Already-aggregated totals

        Returns:
            Calculated percentage value
        """
        if metric_name == "percent_dead_methods":
            # Recalculate from dead_methods and call graph data
            # Calculate dead_methods total directly from file_metrics
            # (Can't rely on aggregated_metrics since metrics are processed in arbitrary order)
            total_dead = sum(
                float(fm.get("dead_methods", 0))
                for fm in file_metrics
                if "dead_methods" in fm and isinstance(fm["dead_methods"], (int, float))
            )

            # Total methods = sum of all methods in call graphs across files
            total_methods = 0
            for fm in file_metrics:
                # Each file's call_graph is a dict mapping method names to their calls
                call_graph = fm.get("call_graph", {})
                if isinstance(call_graph, dict):
                    total_methods += len(call_graph)

            if total_methods == 0:
                return 0.0

            return (total_dead / total_methods) * 100

        if metric_name == "type_coverage_overall":
            # Recalculate from typed_parameters + typed_returns / total_parameters + total_returns
            # Calculate totals directly from file_metrics
            total_typed_params = sum(
                float(fm.get("typed_parameters", 0))
                for fm in file_metrics
                if "typed_parameters" in fm and isinstance(fm["typed_parameters"], (int, float))
            )
            total_params = sum(
                float(fm.get("total_parameters", 0))
                for fm in file_metrics
                if "total_parameters" in fm and isinstance(fm["total_parameters"], (int, float))
            )
            total_typed_returns = sum(
                float(fm.get("typed_returns", 0))
                for fm in file_metrics
                if "typed_returns" in fm and isinstance(fm["typed_returns"], (int, float))
            )
            total_returns = sum(
                float(fm.get("total_returns", 0))
                for fm in file_metrics
                if "total_returns" in fm and isinstance(fm["total_returns"], (int, float))
            )

            total_typed = total_typed_params + total_typed_returns
            total_items = total_params + total_returns

            if total_items == 0:
                return 0.0

            return (total_typed / total_items) * 100

        # Fallback to simple mean for unknown special cases
        values = [
            float(fm[metric_name])
            for fm in file_metrics
            if metric_name in fm and isinstance(fm[metric_name], (int, float))
        ]
        logger.warning(
            f"Special percentage metric '{metric_name}' not implemented. "
            f"Using simple mean (may be inaccurate)."
        )
        return statistics.mean(values) if values else 0.0

    def aggregate_by_directory(
        self,
        file_metrics: List[Dict[str, Any]],
    ) -> Dict[str, Dict[str, Any]]:
        """
        Aggregate metrics grouped by directory.

        Args:
            file_metrics: List of metric dicts with 'filepath'

        Returns:
            Dict mapping directory path to aggregated metrics
        """
        from pathlib import Path

        # Group by directory
        by_directory: Dict[str, List[Dict[str, Any]]] = {}

        for fm in file_metrics:
            filepath = fm.get("filepath", "")
            if not filepath:
                continue

            directory = str(Path(filepath).parent)
            if directory not in by_directory:
                by_directory[directory] = []
            by_directory[directory].append(fm)

        # Aggregate each directory
        result = {}
        for directory, metrics in by_directory.items():
            result[directory] = self.aggregate(metrics)

        return result

    def compare_to_baseline(
        self,
        current_metrics: Dict[str, float],
        baseline_metrics: Dict[str, float],
    ) -> Dict[str, Dict[str, Any]]:
        """
        Compare current metrics to a baseline.

        Args:
            current_metrics: Current metric values
            baseline_metrics: Baseline metric values to compare against

        Returns:
            Dictionary with comparison results for each metric
        """
        comparisons = {}

        for metric_name in current_metrics:
            if metric_name not in baseline_metrics:
                continue

            current = current_metrics[metric_name]
            baseline = baseline_metrics[metric_name]

            if baseline == 0:
                percent_change = 0.0
            else:
                percent_change = ((current - baseline) / baseline) * 100

            comparisons[metric_name] = {
                "current": current,
                "baseline": baseline,
                "absolute_change": current - baseline,
                "percent_change": percent_change,
                "improved": self._is_improvement(metric_name, current, baseline),
            }

        return comparisons

    def _is_improvement(
        self,
        metric_name: str,
        current: float,
        baseline: float,
    ) -> bool:
        """
        Determine if current value is an improvement over baseline.

        Args:
            metric_name: Metric name
            current: Current value
            baseline: Baseline value

        Returns:
            True if current is better than baseline
        """
        # Load config to check if higher is better
        config = self.config_loader.get_metric_config(metric_name)

        if config and config.higherIsBetter:
            return current > baseline
        else:
            # Default: lower is better
            return current < baseline
