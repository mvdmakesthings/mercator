"""
Metric evaluation against thresholds.

This module evaluates calculated metrics against configured thresholds
to assign severity levels and determine quality status.
"""

import logging
from typing import List, Literal, Optional, Union

from code_analysis.metrics.models import MetricConfig, MetricEvaluation

logger = logging.getLogger(__name__)

SeverityLevel = Literal["normal", "warning", "high", "critical", "unknown"]


class MetricEvaluator:
    """
    Evaluates metrics against configured thresholds.

    Assigns severity levels based on threshold values and determines
    whether metrics are within acceptable bounds.

    Example:
        >>> config = MetricConfig(
        ...     min=0, max=10, type="average",
        ...     severity={"warning": 10, "high": 20, "critical": 30},
        ...     higher_is_better=False,
        ...     description="Test metric"
        ... )
        >>> evaluator = MetricEvaluator()
        >>> result = evaluator.evaluate("test_metric", 15.0, config)
        >>> print(result.severity)
        'warning'
    """

    def evaluate(
        self,
        metric_name: str,
        value: float,
        config: MetricConfig,
    ) -> MetricEvaluation:
        """
        Evaluate a metric value against its configuration.

        Args:
            metric_name: Name of the metric
            value: Calculated metric value
            config: Metric configuration with thresholds

        Returns:
            MetricEvaluation with severity and status information
        """
        # Check if within bounds
        within_bounds = config.min <= value <= config.max

        # Determine severity
        severity = self._determine_severity(value, config)

        # Generate message if needed
        message = None
        threshold_exceeded = None

        if not within_bounds:
            if value < config.min:
                message = f"Value {value:.2f} is below minimum {config.min}"
            else:
                message = f"Value {value:.2f} exceeds maximum {config.max}"

        if severity != "normal":
            threshold_exceeded = severity
            if message is None:
                message = self._generate_severity_message(
                    metric_name, value, severity, config
                )

        return MetricEvaluation(
            name=metric_name,
            value=value,
            severity=severity,
            within_bounds=within_bounds,
            message=message,
            threshold_exceeded=threshold_exceeded,
        )

    def _determine_severity(
        self,
        value: float,
        config: MetricConfig,
    ) -> SeverityLevel:
        """
        Determine the severity level for a metric value.

        Args:
            value: Metric value
            config: Metric configuration

        Returns:
            Severity level: "normal", "warning", "high", "critical", or "unknown"
        """
        severity_config = config.severity

        # Handle range-based severity (for metrics like comment_density)
        if config.type == "percentage" and self._is_range_based_severity(
            severity_config
        ):
            return self._evaluate_range_based_severity(value, severity_config)

        # Handle standard threshold-based severity
        return self._evaluate_threshold_based_severity(
            value, severity_config, config.higher_is_better
        )

    def _is_range_based_severity(
        self, severity_config: dict
    ) -> bool:
        """Check if severity config uses range-based thresholds."""
        # Range-based if any severity value is a list [min, max]
        return any(
            isinstance(v, list) for v in severity_config.values()
        )

    def _evaluate_range_based_severity(
        self,
        value: float,
        severity_config: dict,
    ) -> SeverityLevel:
        """
        Evaluate severity for range-based thresholds.

        Used for metrics where values should be within a range (e.g., comment_density).

        Args:
            value: Metric value
            severity_config: Severity configuration with ranges

        Returns:
            Severity level
        """
        # Check critical range first (most severe)
        if "critical" in severity_config:
            critical = severity_config["critical"]
            if isinstance(critical, list) and len(critical) == 2:
                if value <= critical[0] or value >= critical[1]:
                    return "critical"

        # Check high range
        if "high" in severity_config:
            high = severity_config["high"]
            if isinstance(high, list) and len(high) == 2:
                if value <= high[0] or value >= high[1]:
                    return "high"

        # Check warning range
        if "warning" in severity_config:
            warning = severity_config["warning"]
            if isinstance(warning, list) and len(warning) == 2:
                if value <= warning[0] or value >= warning[1]:
                    return "warning"

        return "normal"

    def _evaluate_threshold_based_severity(
        self,
        value: float,
        severity_config: dict,
        higher_is_better: bool,
    ) -> SeverityLevel:
        """
        Evaluate severity for standard threshold-based metrics.

        Args:
            value: Metric value
            severity_config: Severity thresholds
            higher_is_better: Whether higher values indicate better quality

        Returns:
            Severity level
        """
        # Extract threshold values
        warning = self._get_threshold_value(severity_config.get("warning"))
        high = self._get_threshold_value(severity_config.get("high"))
        critical = self._get_threshold_value(severity_config.get("critical"))

        if higher_is_better:
            # For "higher is better" metrics, reverse the logic
            # (lower values are worse)
            if critical is not None and value <= critical:
                return "critical"
            if high is not None and value <= high:
                return "high"
            if warning is not None and value <= warning:
                return "warning"
        else:
            # For "lower is better" metrics (default)
            # (higher values are worse)
            if critical is not None and value >= critical:
                return "critical"
            if high is not None and value >= high:
                return "high"
            if warning is not None and value >= warning:
                return "warning"

        return "normal"

    def _get_threshold_value(
        self, threshold: Optional[Union[float, List[float]]]
    ) -> Optional[float]:
        """
        Extract threshold value, handling both scalar and list formats.

        Args:
            threshold: Threshold value (float or list)

        Returns:
            Float threshold value or None
        """
        if threshold is None:
            return None
        if isinstance(threshold, (int, float)):
            return float(threshold)
        if isinstance(threshold, list) and len(threshold) > 0:
            # For lists, use the first value
            return float(threshold[0])
        return None

    def _generate_severity_message(
        self,
        metric_name: str,
        value: float,
        severity: str,
        config: MetricConfig,
    ) -> str:
        """
        Generate a human-readable message about the severity.

        Args:
            metric_name: Metric name
            value: Metric value
            severity: Severity level
            config: Metric configuration

        Returns:
            Human-readable message
        """
        if config.higher_is_better:
            direction = "below"
            suggestion = "Consider improving this metric"
        else:
            direction = "above"
            suggestion = "Consider refactoring to reduce this metric"

        threshold = self._get_threshold_value(config.severity.get(severity))
        if threshold:
            return (
                f"{metric_name} value {value:.2f} is {direction} "
                f"{severity} threshold ({threshold:.2f}). {suggestion}."
            )
        else:
            return (
                f"{metric_name} value {value:.2f} triggered {severity} severity. "
                f"{suggestion}."
            )

    def evaluate_batch(
        self,
        metrics: dict,
        configs: dict,
    ) -> List[MetricEvaluation]:
        """
        Evaluate multiple metrics at once.

        Args:
            metrics: Dict of metric_name -> value
            configs: Dict of metric_name -> MetricConfig

        Returns:
            List of MetricEvaluations
        """
        evaluations = []

        for metric_name, value in metrics.items():
            # Skip non-numeric metrics (defense in depth)
            if not isinstance(value, (int, float)):
                logger.debug(f"Skipping evaluation for non-numeric metric '{metric_name}'")
                continue

            config = configs.get(metric_name)

            if config is None:
                # No configuration available, mark as unknown
                evaluations.append(
                    MetricEvaluation(
                        name=metric_name,
                        value=value,
                        severity="unknown",
                        within_bounds=True,
                        message="No configuration available for this metric",
                    )
                )
            else:
                evaluations.append(
                    self.evaluate(metric_name, value, config)
                )

        return evaluations
