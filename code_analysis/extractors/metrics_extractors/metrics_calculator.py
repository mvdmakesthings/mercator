# pylint: disable=line-too-long
"""
Metrics calculation utilities for code analysis.
"""
import re

from code_analysis.config import settings
from code_analysis.extractors.metrics_extractors.api_surface import (
    calculate_api_surface_area_metrics,
)
from code_analysis.extractors.metrics_extractors.cbo import calculate_cbo_metrics
from code_analysis.extractors.metrics_extractors.comment_density import (
    calculate_comment_density_metrics,
)
from code_analysis.extractors.metrics_extractors.cyclomatic import (
    calculate_cyclomatic_complexity_metrics,
)
from code_analysis.extractors.metrics_extractors.dead_code import (
    calculate_dead_code_metrics,
)
from code_analysis.extractors.metrics_extractors.duplication import (
    calculate_duplication_metrics,
)
from code_analysis.extractors.metrics_extractors.fan import calculate_fan_in_out_metrics
from code_analysis.extractors.metrics_extractors.halstead import (
    calculate_halstead_metrics,
)
from code_analysis.extractors.metrics_extractors.inheritance import (
    calculate_inheritance_metrics,
)
from code_analysis.extractors.metrics_extractors.lcom import calculate_lcom_metrics
from code_analysis.extractors.metrics_extractors.loc import calculate_loc_metrics
from code_analysis.extractors.metrics_extractors.maintainability_index import (
    calculate_maintainability_index,
)
from code_analysis.extractors.metrics_extractors.method_length import (
    calculate_method_length_metrics,
)
from code_analysis.extractors.metrics_extractors.nesting_depth import (
    calculate_nesting_depth,
)
from code_analysis.extractors.metrics_extractors.rfc import calculate_rfc_metrics


def _get_class_names(code: str):
    class_names = set()
    class_pattern = re.compile(r"class\s+(\w+)")
    for match in class_pattern.finditer(code):
        class_names.add(match.group(1))
    return class_names


def _evaluate_metric(metric_name, value, metrics_config):
    """
    Evaluate a metric against thresholds defined in the configuration.

    Args:
        metric_name: Name of the metric to evaluate
        value: The metric value
        metrics_config: Configuration containing thresholds

    Returns:
        Dictionary with evaluation results (severity level)
    """
    if metric_name not in metrics_config:
        return {"severity": "unknown"}

    config = metrics_config[metric_name]
    severity_levels = config.get("severity", {})
    higher_is_better = config.get("higherIsBetter", False)

    # Default severity is "normal"
    result = {"severity": "normal"}

    # Check if metric is within bounds
    min_val = config.get("min", 0)
    max_val = config.get("max", float("inf"))

    # For percentage metrics with range-based severity
    if config.get("type") == "percentage" and isinstance(
        next(iter(severity_levels.values()), None), list
    ):
        for level, bounds in severity_levels.items():
            if not (
                isinstance(value, (int, float))
                and isinstance(bounds, (list, tuple))
                and len(bounds) == 2
            ):
                continue
            if value < bounds[0] or value > bounds[1]:
                result["severity"] = level
                break
    else:
        # Handle standard thresholds
        for level, threshold in severity_levels.items():
            # If threshold is a list, skip (should only be in percentage/range case)
            if isinstance(threshold, (list, tuple)):
                continue
            if higher_is_better:
                if isinstance(value, (int, float)) and isinstance(
                    threshold, (int, float)
                ):
                    if value < threshold:
                        result["severity"] = level
                        break
            else:
                if isinstance(value, (int, float)) and isinstance(
                    threshold, (int, float)
                ):
                    if value > threshold:
                        result["severity"] = level
                        break

    # Add additional context
    if (
        isinstance(value, (int, float))
        and isinstance(min_val, (int, float))
        and isinstance(max_val, (int, float))
    ):
        if min_val <= value <= max_val:
            result["status"] = "within_bounds"
        elif value < min_val:
            result["status"] = "below_min"
        else:
            result["status"] = "above_max"
    else:
        result["status"] = "unknown_type"

    result["weight"] = metrics_config.get("weights", {}).get(metric_name, 1)
    result["description"] = config.get("description", "")

    return result


# amazonq-ignore-next-line
def calculate_metrics(code: str):
    """
    Calculate code metrics such as cyclomatic complexity and maintainability index.
    Also computes Halstead, inheritance, CBO, and LCOM metrics.
    Evaluates each metric against thresholds defined in configuration.
    Returns a dictionary of metrics with evaluation results.

    Args:
        code: Source code as string
    """
    if not isinstance(code, str) or not code.strip():
        raise ValueError("Invalid input: 'code' must be a non-empty string.")

    # Load metrics configuration
    try:
        metrics_config = settings.load_metrics_config()["metrics"]
        weights = settings.load_metrics_config().get("weights", {})
    except Exception as e:
        # If config can't be loaded, continue without evaluation
        metrics_config = {}
        weights = {}
        print(f"Warning: Could not load metrics configuration: {e}")

    class_names = _get_class_names(code)
    metrics = {}

    metrics.update(calculate_cyclomatic_complexity_metrics(code, class_names))
    metrics.update(calculate_nesting_depth(code, class_names))
    metrics.update(calculate_dead_code_metrics(code, class_names))
    metrics.update(calculate_api_surface_area_metrics(code, class_names))
    metrics.update(calculate_method_length_metrics(code, class_names))
    metrics.update(calculate_inheritance_metrics(code))
    metrics.update(calculate_cbo_metrics(code, class_names))
    metrics.update(calculate_lcom_metrics(code, class_names))
    metrics.update(calculate_rfc_metrics(code, class_names))
    metrics.update(calculate_fan_in_out_metrics(code, class_names))
    metrics.update(calculate_comment_density_metrics(code))
    metrics.update(calculate_duplication_metrics(code))

    halstead = calculate_halstead_metrics(code)
    loc_metrics = calculate_loc_metrics(code)
    metrics.update(halstead)
    metrics.update(loc_metrics)
    halstead_volume = halstead.get("halstead_volume", 0)
    cyclomatic_complexity = metrics.get("max_cyclomatic_complexity", 0)
    lines_of_code = loc_metrics.get("loc", 0)

    maintainability_index = calculate_maintainability_index(
        halstead_volume, cyclomatic_complexity, lines_of_code
    )
    metrics.update(maintainability_index)

    # Defensive: flatten any dict values with a single key (e.g., {'maintainability_index': 85.0})
    for k, v in list(metrics.items()):
        if isinstance(v, dict) and len(v) == 1:
            only_key = next(iter(v))
            metrics[k] = v[only_key]

    # Evaluate each metric against thresholds
    if metrics_config:
        evaluation_results = {}
        for metric_name, value in metrics.items():
            if metric_name in metrics_config:
                evaluation = _evaluate_metric(metric_name, value, metrics_config)
                evaluation_results[f"{metric_name}_evaluation"] = evaluation
        metrics.update(evaluation_results)

    # Defensive: flatten any dict values again after evaluation (in case any remain)
    for k, v in list(metrics.items()):
        if isinstance(v, dict) and len(v) == 1:
            only_key = next(iter(v))
            metrics[k] = v[only_key]

    return metrics


def calculate_codebase_metrics(file_metrics_list):
    """
    Calculate aggregate metrics for an entire codebase by combining individual file metrics.

    Args:
        file_metrics_list: List of dictionaries containing metrics for each file

    Returns:
        Dictionary with aggregated codebase metrics including min, max, total, and average values
    """
    if not file_metrics_list:
        return {}

    # Get metrics configuration to determine how to aggregate each metric
    try:
        metrics_config = settings.load_metrics_config()["metrics"]
    except Exception as e:
        # If config can't be loaded, use simple aggregation logic
        metrics_config = {}
        print(f"Warning: Could not load metrics configuration: {e}")

    # Initialize result dictionary
    codebase_metrics = {
        "files_analyzed": len(file_metrics_list),
        "file_metrics": file_metrics_list,  # Keep original metrics for reference if needed
    }

    # Find all unique metrics across all files
    all_metrics = set()
    for file_metrics in file_metrics_list:
        all_metrics.update(
            key for key in file_metrics.keys() if not key.endswith("_evaluation")
        )

    # For each metric, calculate aggregated values
    for metric_name in all_metrics:
        # Skip evaluation results
        if metric_name.endswith("_evaluation") or metric_name == "overall_code_health":
            continue

        # Get all values for this metric across files (ignoring None/missing values)
        values = [
            file_metrics.get(metric_name)
            for file_metrics in file_metrics_list
            if metric_name in file_metrics and file_metrics.get(metric_name) is not None
        ]

        if not values:
            continue  # Skip if no valid values found

        # Calculate aggregated metrics
        try:
            # Handle numeric metrics
            if all(isinstance(v, (int, float)) for v in values):
                codebase_metrics[f"{metric_name}_min"] = min(values)
                codebase_metrics[f"{metric_name}_max"] = max(values)
                codebase_metrics[f"{metric_name}_total"] = sum(values)
                codebase_metrics[f"{metric_name}_avg"] = sum(values) / len(values)

                # Get metric type from config to determine primary aggregation
                metric_type = "total"  # Default type
                if metric_name in metrics_config:
                    metric_type = metrics_config[metric_name].get("type", "total")

                # For metrics that are naturally averages, use the average as the main value
                if metric_type == "average" or metric_name.startswith("avg_"):
                    codebase_metrics[metric_name] = codebase_metrics[
                        f"{metric_name}_avg"
                    ]
                # For metrics that are naturally totals, use the sum as the main value
                elif metric_type == "total":
                    codebase_metrics[metric_name] = codebase_metrics[
                        f"{metric_name}_total"
                    ]
                # For percentage metrics, recalculate as a weighted average
                elif metric_type == "percentage":
                    # For percentages, we need to weight by the size of each file
                    file_sizes = [fm.get("loc", 1) for fm in file_metrics_list]
                    weighted_values = [
                        v * size for v, size in zip(values, file_sizes) if v is not None
                    ]
                    total_size = sum(file_sizes)
                    codebase_metrics[metric_name] = (
                        sum(weighted_values) / total_size if total_size > 0 else 0
                    )
        except Exception as e:
            print(f"Warning: Failed to aggregate metric '{metric_name}': {e}")

    # Evaluate the aggregated metrics against thresholds
    if metrics_config:
        evaluation_results = {}
        for metric_name, value in codebase_metrics.items():
            # Only evaluate primary metrics, not min/max/avg/total derivatives
            if metric_name in metrics_config and not any(
                metric_name.endswith(suffix)
                for suffix in ["_min", "_max", "_avg", "_total"]
            ):
                evaluation = _evaluate_metric(metric_name, value, metrics_config)
                evaluation_results[f"{metric_name}_evaluation"] = evaluation

        # Add evaluation results to metrics dictionary
        codebase_metrics.update(evaluation_results)

        # Calculate overall codebase health score
        weights = settings.load_metrics_config().get("weights", {})
        if weights:
            total_weighted_score = 0
            total_weight = 0

            for metric_name, value in codebase_metrics.items():
                if metric_name in weights and isinstance(value, (int, float)):
                    weight = weights[metric_name]
                    metric_config = metrics_config.get(metric_name, {})

                    # Normalize score between 0-1
                    min_val = metric_config.get("min", 0)
                    max_val = metric_config.get("max", value * 2)
                    range_val = max_val - min_val

                    if range_val > 0:
                        if metric_config.get("higherIsBetter", False):
                            normalized_score = min(
                                1, max(0, (value - min_val) / range_val)
                            )
                        else:
                            normalized_score = min(
                                1, max(0, 1 - (value - min_val) / range_val)
                            )

                        total_weighted_score += normalized_score * weight
                        total_weight += weight

            if total_weight > 0:
                codebase_metrics["overall_codebase_health"] = (
                    total_weighted_score / total_weight
                )

    return codebase_metrics
