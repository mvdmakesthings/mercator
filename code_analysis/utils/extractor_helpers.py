"""
Shared Utility Functions for Metric Extractors.

This module provides common patterns and helper functions used across
multiple metric extractors, eliminating code duplication and ensuring
consistent behavior.
"""

from typing import Any, Callable, Dict, List, Optional


def validate_context(
    context: Optional[Dict[str, Any]],
    required_keys: Optional[List[str]] = None,
) -> bool:
    """
    Validate that a context dictionary exists and contains required keys.

    Args:
        context: The context dictionary to validate
        required_keys: Optional list of keys that must be present in context

    Returns:
        True if context is valid, False otherwise

    Example:
        >>> if not validate_context(context, ["call_graph", "entry_points"]):
        >>>     return create_empty_metrics_result(["dead_methods"])
    """
    if not context:
        return False

    if required_keys:
        return all(key in context for key in required_keys)

    return True


def create_empty_metrics_result(metric_names: List[str]) -> Dict[str, Any]:
    """
    Create an empty metrics result dictionary with zero/empty values.

    Provides a standardized fallback when metric extraction cannot proceed
    (e.g., missing dependencies, empty input, validation failures).

    Args:
        metric_names: List of metric names to initialize with zero/empty values

    Returns:
        Dictionary mapping each metric name to an appropriate zero value

    Value types:
        - Names ending in "_count", "max_", "min_", "num_": 0 (int)
        - Names ending in "_percent", "_density", "avg_", "ratio": 0.0 (float)
        - Names ending in "_details", "_list", "_per_": [] (empty list) or {} (empty dict)
        - Default: 0

    Example:
        >>> result = create_empty_metrics_result(["dead_methods", "percent_dead_methods", "dead_methods_details"])
        >>> # Returns: {"dead_methods": 0, "percent_dead_methods": 0.0, "dead_methods_details": []}
    """
    result: Dict[str, Any] = {}

    for metric_name in metric_names:
        metric_lower = metric_name.lower()

        # Lists/arrays
        if metric_lower.endswith(("_details", "_list")):
            result[metric_name] = []
        # Dictionaries
        elif metric_lower.endswith("_per_") or "_per_class" in metric_lower or "_per_method" in metric_lower:
            result[metric_name] = {}
        # Floats (percentages, ratios, averages)
        elif any(
            metric_lower.startswith(prefix)
            for prefix in ["avg_", "percent_", "ratio_"]
        ) or any(
            metric_lower.endswith(suffix)
            for suffix in ["_density", "_percent", "_ratio", "_average"]
        ):
            result[metric_name] = 0.0
        # Integers (counts, max, min)
        else:
            result[metric_name] = 0

    return result


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning a default value if denominator is zero.

    Args:
        numerator: The dividend
        denominator: The divisor
        default: Value to return if denominator is zero (default: 0.0)

    Returns:
        numerator / denominator if denominator != 0, else default

    Example:
        >>> density = safe_divide(comment_lines, total_lines) * 100
        >>> # Returns 0.0 if total_lines is 0, avoiding ZeroDivisionError
    """
    return numerator / denominator if denominator != 0 else default


def round_metrics(
    metrics: Dict[str, Any],
    precision: int = 2,
    keys_to_round: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Round float values in a metrics dictionary to specified precision.

    Args:
        metrics: Dictionary of metrics to round
        precision: Number of decimal places (default: 2)
        keys_to_round: Optional list of specific keys to round. If None, rounds all floats.

    Returns:
        New dictionary with rounded values

    Example:
        >>> metrics = {"avg": 10.123456, "max": 20, "ratio": 0.456789}
        >>> round_metrics(metrics)
        >>> # Returns: {"avg": 10.12, "max": 20, "ratio": 0.46}
    """
    result = {}

    for key, value in metrics.items():
        # If specific keys provided, only round those
        if keys_to_round and key not in keys_to_round:
            result[key] = value
            continue

        # Round floats
        if isinstance(value, float):
            result[key] = round(value, precision)
        else:
            result[key] = value

    return result


def aggregate_class_metrics(
    classes: List[Any],
    metric_fn: Callable[[Any], float],
    metric_name: str,
) -> Dict[str, Any]:
    """
    Aggregate a metric across all classes.

    Args:
        classes: List of ClassInfo objects
        metric_fn: Function that takes a ClassInfo and returns a numeric metric value
        metric_name: Name of the metric for the output key

    Returns:
        Dictionary with max, min, avg, and per-class metrics

    Example:
        >>> def get_method_count(cls): return len(cls.methods)
        >>> result = aggregate_class_metrics(classes, get_method_count, "methods_per_class")
        >>> # Returns: {"max_methods_per_class": 10, "avg_methods_per_class": 5.5, ...}
    """
    if not classes:
        return {
            f"max_{metric_name}": 0,
            f"min_{metric_name}": 0,
            f"avg_{metric_name}": 0.0,
            f"{metric_name}_per_class": {},
        }

    per_class = {}
    values = []

    for cls in classes:
        value = metric_fn(cls)
        per_class[cls.name] = value
        values.append(value)

    return {
        f"max_{metric_name}": max(values) if values else 0,
        f"min_{metric_name}": min(values) if values else 0,
        f"avg_{metric_name}": round(sum(values) / len(values), 2) if values else 0.0,
        f"{metric_name}_per_class": per_class,
    }
