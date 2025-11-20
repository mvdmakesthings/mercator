"""
metrics_summary.py

This module provides functions for formatting and displaying codebase metrics summaries
for Mercator code analysis toolkit.
"""
import logging
from typing import Any, Dict, List

from tabulate import tabulate

from code_analysis.config import get_default_config


def display_metrics_summary(
    codebase_metrics: Dict[str, Any], detailed: bool = False
) -> str:
    """
    Create a human-readable summary of codebase metrics with thresholds and status.
    Now displays metrics in a table format for better readability.

    Args:
        codebase_metrics: Dictionary of codebase-level metrics
        detailed: Whether to include detailed information about all metrics

    Returns:
        String containing the formatted summary
    """

    if not codebase_metrics:
        return "No codebase metrics available."

    try:
        config = get_default_config()
        metrics_config = config.load_metrics_config()["metrics"]
    except (ValueError, TypeError) as e:
        # Handle specific exceptions instead of broad Exception
        metrics_config = {}
        logging.warning("Failed to load metrics configuration: %s", e)

    # Helper to format values and thresholds for display
    def _fmt_metric_value(val: Any, metric_type: str) -> Any:
        """Legacy function for formatting threshold values (preserves backward compatibility)."""
        if metric_type == "percentage":
            if isinstance(val, (int, float)):
                return f"{val:.0f}%" if val > 1 else f"{val*100:.0f}%"
            if isinstance(val, (list, tuple)):
                return [f"{v:.0f}%" if v > 1 else f"{v*100:.0f}%" for v in val]
        return val

    def _format_value(val: Any, metric_type: str) -> str:
        """
        Robustly format metric values for display, handling all value types.

        Handles: int, float, bool, dict, list, str, percentage
        Prevents crashes on complex types from extractors like secret_detection, sast, test_quality.

        Args:
            val: The metric value to format
            metric_type: Type from metricsConfig (percentage, average, total, etc.)

        Returns:
            Formatted string representation
        """
        # Handle percentage type specially
        if metric_type == "percentage":
            if isinstance(val, (int, float)):
                return f"{val:.0f}%" if val > 1 else f"{val*100:.0f}%"
            if isinstance(val, (list, tuple)):
                formatted = [f"{v:.0f}%" if v > 1 else f"{v*100:.0f}%" for v in val]
                return str(formatted)

        # Handle different value types
        if isinstance(val, bool):
            return "Yes" if val else "No"
        elif isinstance(val, (int, float)):
            # Format numeric values with 2 decimal places
            return f"{val:.2f}"
        elif isinstance(val, dict):
            # Format dictionaries as "N items" or show empty
            if not val:
                return "None"
            return f"{len(val)} items"
        elif isinstance(val, (list, tuple)):
            # Format lists/arrays as "N items" or show empty
            if not val:
                return "None"
            return f"{len(val)} items"
        elif val is None:
            return "None"
        else:
            # Fallback: convert to string
            return str(val)

    # Format overall health score
    summary_lines = []

    if "overall_codebase_health" in codebase_metrics:
        health_score = (
            codebase_metrics["overall_codebase_health"] * 100
        )  # Convert to percentage
        summary_lines.append(f"Overall Codebase Health: {health_score:.1f}%")

    summary_lines.append(f"Files Analyzed: {codebase_metrics.get('files_analyzed', 0)}")
    summary_lines.append("")

    # Group metrics by their evaluation status
    metric_groups: Dict[str, List[Dict[str, Any]]] = {
        "critical": [],
        "high": [],
        "warning": [],
        "normal": [],
        "unknown": [],
    }

    # Collect metrics with their details
    for metric_name, value in sorted(codebase_metrics.items()):
        # Skip special keys and derived metrics
        if (
            metric_name in ["files_analyzed", "file_metrics", "overall_codebase_health"]
            or any(
                metric_name.endswith(suffix)
                for suffix in ["_min", "_max", "_avg", "_total"]
            )
            or metric_name.endswith("_evaluation")
        ):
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
            "evaluation": evaluation,
        }

        # Group by severity
        if severity in metric_groups:
            metric_groups[severity].append(metric_info)

    # Table display for each severity group
    def metrics_table(metrics: List[Dict[str, Any]], group_name: str) -> str:
        if not metrics:
            return ""
        headers = ["Metric", "Value", "Threshold", "Description"]
        rows = []
        for metric in metrics:
            config = metric["config"]
            metric_type = config.get("type", "")
            threshold_val = config.get("severity", {}).get(group_name, 0)
            threshold = _fmt_metric_value(threshold_val, metric_type)
            value = metric["value"]
            # Use robust _format_value() to handle all value types (int, float, bool, dict, list, str)
            value_disp = _format_value(value, metric_type)
            description = config.get("description", "")
            rows.append([metric["name"], value_disp, threshold, description])
        return tabulate(
            rows, headers, tablefmt="fancy_grid", maxcolwidths=[None, None, None, 30]
        )

    for severity, group in [
        ("critical", metric_groups["critical"]),
        ("high", metric_groups["high"]),
        ("warning", metric_groups["warning"]),
    ]:
        if group:
            summary_lines.append(f"\n{severity.upper()} ISSUES:")
            summary_lines.append(metrics_table(group, severity))

    # Display unconfigured metrics with guidance
    if metric_groups["unknown"]:
        summary_lines.append("\n⚠️  UNCONFIGURED METRICS (add to metricsConfig.json):")
        summary_lines.append(metrics_table(metric_groups["unknown"], "unknown"))

    if detailed and metric_groups["normal"]:
        summary_lines.append("\nNORMAL METRICS:")
        summary_lines.append(metrics_table(metric_groups["normal"], "normal"))

    # File-level summary table
    if "file_metrics" in codebase_metrics and detailed:
        worst_files = []
        for file_metric in codebase_metrics["file_metrics"]:
            if "overall_code_health" in file_metric and "filepath" in file_metric:
                worst_files.append(
                    (file_metric["filepath"], file_metric["overall_code_health"])
                )
        if worst_files:
            worst_files.sort(key=lambda x: x[1])
            summary_lines.append("\nFILES NEEDING MOST ATTENTION:")
            file_rows = [[fp, f"{health*100:.1f}%"] for fp, health in worst_files[:5]]
            summary_lines.append(
                tabulate(file_rows, ["File", "Health Score"], tablefmt="fancy_grid")
            )

    return "\n".join(summary_lines)
