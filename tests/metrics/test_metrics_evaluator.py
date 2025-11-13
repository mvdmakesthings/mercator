"""
Tests for MetricEvaluator.

This module tests threshold evaluation logic, severity determination,
and edge cases in metric evaluation against configured thresholds.
"""

import pytest

from code_analysis.metrics.evaluator import MetricEvaluator
from code_analysis.metrics.models import MetricConfig


class TestMetricEvaluator:
    """Test suite for MetricEvaluator."""

    def setup_method(self):
        """Set up test fixtures."""
        self.evaluator = MetricEvaluator()

    def test_evaluate_lower_is_better_normal(self):
        """Test evaluation of 'lower is better' metric in normal range."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 5.0, config)

        assert result.name == "test_metric"
        assert result.value == 5.0
        assert result.severity == "normal"
        assert result.within_bounds is True
        assert result.threshold_exceeded is None

    def test_evaluate_lower_is_better_warning(self):
        """Test evaluation of 'lower is better' metric at warning level."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 15.0, config)

        assert result.severity == "warning"
        assert result.threshold_exceeded == "warning"
        assert result.message is not None

    def test_evaluate_lower_is_better_high(self):
        """Test evaluation of 'lower is better' metric at high severity."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 25.0, config)

        assert result.severity == "high"
        assert result.threshold_exceeded == "high"

    def test_evaluate_lower_is_better_critical(self):
        """Test evaluation of 'lower is better' metric at critical severity."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 35.0, config)

        assert result.severity == "critical"
        assert result.threshold_exceeded == "critical"

    def test_evaluate_higher_is_better_normal(self):
        """Test evaluation of 'higher is better' metric in normal range."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 80.0, config)

        assert result.severity == "normal"
        assert result.within_bounds is True

    def test_evaluate_higher_is_better_warning(self):
        """Test evaluation of 'higher is better' metric at warning level."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 65.0, config)

        assert result.severity == "warning"
        assert result.threshold_exceeded == "warning"

    def test_evaluate_higher_is_better_high(self):
        """Test evaluation of 'higher is better' metric at high severity."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 45.0, config)

        assert result.severity == "high"

    def test_evaluate_higher_is_better_critical(self):
        """Test evaluation of 'higher is better' metric at critical severity."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 25.0, config)

        assert result.severity == "critical"

    def test_evaluate_value_below_min(self):
        """Test evaluation when value is below minimum bound."""
        config = MetricConfig(
            min=10,
            max=100,
            type="average",
            severity={"warning": 50, "high": 70, "critical": 90},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 5.0, config)

        assert result.within_bounds is False
        assert "below minimum" in result.message

    def test_evaluate_value_above_max(self):
        """Test evaluation when value is above maximum bound."""
        config = MetricConfig(
            min=0,
            max=50,
            type="average",
            severity={"warning": 30, "high": 40, "critical": 45},
            higher_is_better=False,
            description="Test metric",
        )

        result = self.evaluator.evaluate("test_metric", 60.0, config)

        assert result.within_bounds is False
        assert "exceeds maximum" in result.message

    def test_evaluate_value_exactly_at_threshold(self):
        """Test evaluation when value is exactly at threshold."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        # Exactly at warning threshold
        result = self.evaluator.evaluate("test_metric", 10.0, config)
        assert result.severity == "warning"

    def test_evaluate_range_based_severity_normal(self):
        """Test range-based severity evaluation in normal range."""
        config = MetricConfig(
            min=0,
            max=100,
            type="percentage",
            severity={
                "warning": [5, 50],  # Outside this range triggers warning
                "high": [2, 60],
                "critical": [0, 70],
            },
            higher_is_better=False,
            description="Comment density",
        )

        # Value within all ranges
        result = self.evaluator.evaluate("comment_density", 20.0, config)
        assert result.severity == "normal"

    def test_evaluate_range_based_severity_warning_low(self):
        """Test range-based severity when value is too low (warning)."""
        config = MetricConfig(
            min=0,
            max=100,
            type="percentage",
            severity={
                "warning": [5, 50],
                "high": [2, 60],
                "critical": [0, 70],
            },
            higher_is_better=False,
            description="Comment density",
        )

        result = self.evaluator.evaluate("comment_density", 4.0, config)
        assert result.severity == "warning"

    def test_evaluate_range_based_severity_warning_high(self):
        """Test range-based severity when value is too high (warning)."""
        config = MetricConfig(
            min=0,
            max=100,
            type="percentage",
            severity={
                "warning": [5, 50],
                "high": [2, 60],
                "critical": [0, 70],
            },
            higher_is_better=False,
            description="Comment density",
        )

        result = self.evaluator.evaluate("comment_density", 55.0, config)
        assert result.severity == "warning"

    def test_evaluate_range_based_severity_critical(self):
        """Test range-based severity at critical level."""
        config = MetricConfig(
            min=0,
            max=100,
            type="percentage",
            severity={
                "warning": [5, 50],
                "high": [2, 60],
                "critical": [1, 70],
            },
            higher_is_better=False,
            description="Comment density",
        )

        result = self.evaluator.evaluate("comment_density", 75.0, config)
        assert result.severity == "critical"

    def test_evaluate_batch_multiple_metrics(self):
        """Test batch evaluation with multiple metrics."""
        config1 = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Metric 1",
        )
        config2 = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Metric 2",
        )

        metrics = {"metric1": 5.0, "metric2": 80.0}
        configs = {"metric1": config1, "metric2": config2}

        results = self.evaluator.evaluate_batch(metrics, configs)

        assert len(results) == 2
        assert all(r.severity == "normal" for r in results)

    def test_evaluate_batch_missing_config(self):
        """Test batch evaluation with missing config marks as unknown."""
        metrics = {"metric1": 5.0, "metric2": 10.0}
        configs = {}  # No configs

        results = self.evaluator.evaluate_batch(metrics, configs)

        assert len(results) == 2
        assert all(r.severity == "unknown" for r in results)
        assert all("No configuration available" in r.message for r in results)

    def test_evaluate_batch_non_numeric_values(self):
        """Test batch evaluation skips non-numeric values."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test",
        )

        metrics = {
            "numeric_metric": 5.0,
            "dict_metric": {"class_a": 10, "class_b": 20},
            "string_metric": "not a number",
        }
        configs = {"numeric_metric": config}

        results = self.evaluator.evaluate_batch(metrics, configs)

        # Should only evaluate the numeric metric
        assert len(results) == 1
        assert results[0].name == "numeric_metric"

    def test_get_threshold_value_with_none(self):
        """Test _get_threshold_value with None."""
        result = self.evaluator._get_threshold_value(None)
        assert result is None

    def test_get_threshold_value_with_scalar(self):
        """Test _get_threshold_value with scalar."""
        result = self.evaluator._get_threshold_value(42)
        assert result == 42.0

    def test_get_threshold_value_with_float(self):
        """Test _get_threshold_value with float."""
        result = self.evaluator._get_threshold_value(42.5)
        assert result == 42.5

    def test_get_threshold_value_with_list(self):
        """Test _get_threshold_value with list uses first value."""
        result = self.evaluator._get_threshold_value([10, 20])
        assert result == 10.0

    def test_get_threshold_value_with_empty_list(self):
        """Test _get_threshold_value with empty list returns None."""
        result = self.evaluator._get_threshold_value([])
        assert result is None

    def test_generate_severity_message_lower_is_better(self):
        """Test message generation for 'lower is better' metric."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 10, "high": 20, "critical": 30},
            higher_is_better=False,
            description="Test metric",
        )

        message = self.evaluator._generate_severity_message(
            "test_metric", 15.0, "warning", config
        )

        assert "above" in message
        assert "warning" in message
        assert "refactoring" in message

    def test_generate_severity_message_higher_is_better(self):
        """Test message generation for 'higher is better' metric."""
        config = MetricConfig(
            min=0,
            max=100,
            type="average",
            severity={"warning": 70, "high": 50, "critical": 30},
            higher_is_better=True,
            description="Test metric",
        )

        message = self.evaluator._generate_severity_message(
            "test_metric", 65.0, "warning", config
        )

        assert "below" in message
        assert "warning" in message
        assert "improving" in message

    def test_evaluate_with_boundary_values(self):
        """Test evaluation at exact boundary values (min/max)."""
        config = MetricConfig(
            min=10,
            max=90,
            type="average",
            severity={"warning": 50, "high": 70, "critical": 85},
            higher_is_better=False,
            description="Test metric",
        )

        # At minimum boundary
        result = self.evaluator.evaluate("test_metric", 10.0, config)
        assert result.within_bounds is True

        # At maximum boundary
        result = self.evaluator.evaluate("test_metric", 90.0, config)
        assert result.within_bounds is True
        assert result.severity == "critical"  # 90 >= 85
