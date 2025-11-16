"""
Comprehensive tests for code_analysis/utils/extractor_helpers.py

Tests all utility functions used by metric extractors to ensure correct behavior
for validation, empty result creation, safe division, metric rounding, and aggregation.
"""

from typing import Any, Dict

import pytest

from code_analysis.utils.extractor_helpers import (
    aggregate_class_metrics,
    create_empty_metrics_result,
    round_metrics,
    safe_divide,
    validate_context,
)


class TestValidateContext:
    """Tests for validate_context() function."""

    def test_validate_context_with_none(self):
        """None context should return False."""
        assert validate_context(None) is False

    def test_validate_context_with_empty_dict(self):
        """Empty dict is falsy in Python so should return False."""
        assert validate_context({}) is False

    def test_validate_context_with_empty_dict_and_required_keys(self):
        """Empty dict with required keys should return False."""
        assert validate_context({}, ["key1"]) is False

    def test_validate_context_with_all_required_keys_present(self):
        """Context with all required keys should return True."""
        context = {"call_graph": {}, "entry_points": []}
        assert validate_context(context, ["call_graph", "entry_points"]) is True

    def test_validate_context_with_missing_required_key(self):
        """Context missing a required key should return False."""
        context = {"call_graph": {}}
        assert validate_context(context, ["call_graph", "entry_points"]) is False

    def test_validate_context_with_extra_keys(self):
        """Context with extra keys beyond required should return True."""
        context = {"key1": "value1", "key2": "value2", "key3": "value3"}
        assert validate_context(context, ["key1", "key2"]) is True

    def test_validate_context_without_required_keys_parameter(self):
        """Non-empty context without required_keys parameter should return True."""
        context = {"some_key": "some_value"}
        assert validate_context(context) is True


class TestCreateEmptyMetricsResult:
    """Tests for create_empty_metrics_result() function."""

    def test_create_empty_with_count_metrics(self):
        """Metrics ending in _count should get integer 0."""
        result = create_empty_metrics_result(["dead_methods_count", "class_count"])
        assert result == {"dead_methods_count": 0, "class_count": 0}

    def test_create_empty_with_percent_metrics(self):
        """Metrics with percent_ prefix or _percent suffix should get float 0.0."""
        result = create_empty_metrics_result(["percent_dead", "coverage_percent"])
        assert result == {"percent_dead": 0.0, "coverage_percent": 0.0}

    def test_create_empty_with_avg_metrics(self):
        """Metrics with avg_ prefix should get float 0.0."""
        result = create_empty_metrics_result(["avg_complexity", "avg_length"])
        assert result == {"avg_complexity": 0.0, "avg_length": 0.0}

    def test_create_empty_with_ratio_metrics(self):
        """Metrics with ratio_ prefix or _ratio suffix should get float 0.0."""
        result = create_empty_metrics_result(["ratio_public_private", "test_ratio"])
        assert result == {"ratio_public_private": 0.0, "test_ratio": 0.0}

    def test_create_empty_with_density_metrics(self):
        """Metrics ending in _density should get float 0.0."""
        result = create_empty_metrics_result(["comment_density", "code_density"])
        assert result == {"comment_density": 0.0, "code_density": 0.0}

    def test_create_empty_with_details_metrics(self):
        """Metrics ending in _details should get empty list."""
        result = create_empty_metrics_result(["dead_methods_details", "issue_details"])
        assert result == {"dead_methods_details": [], "issue_details": []}

    def test_create_empty_with_list_metrics(self):
        """Metrics ending in _list should get empty list."""
        result = create_empty_metrics_result(["method_list", "class_list"])
        assert result == {"method_list": [], "class_list": []}

    def test_create_empty_with_per_class_metrics(self):
        """Metrics ending in _per_class should get empty dict."""
        result = create_empty_metrics_result(["complexity_per_class", "methods_per_class"])
        assert result == {"complexity_per_class": {}, "methods_per_class": {}}

    def test_create_empty_with_per_method_metrics(self):
        """Metrics ending in _per_method should get empty dict."""
        result = create_empty_metrics_result(["coverage_per_method"])
        assert result == {"coverage_per_method": {}}

    def test_create_empty_with_per_underscore_metrics(self):
        """Metrics ending in _per_ should get empty dict."""
        result = create_empty_metrics_result(["violations_per_"])
        assert result == {"violations_per_": {}}

    def test_create_empty_with_max_min_metrics(self):
        """Metrics with max_ or min_ prefix should get integer 0."""
        result = create_empty_metrics_result(["max_complexity", "min_length"])
        assert result == {"max_complexity": 0, "min_length": 0}

    def test_create_empty_with_num_metrics(self):
        """Metrics with num_ prefix should get integer 0."""
        result = create_empty_metrics_result(["num_classes", "num_methods"])
        assert result == {"num_classes": 0, "num_methods": 0}

    def test_create_empty_with_mixed_metrics(self):
        """Mixed metric types should get appropriate zero values."""
        result = create_empty_metrics_result([
            "dead_methods",
            "percent_dead_methods",
            "dead_methods_details",
            "complexity_per_class",
            "avg_complexity",
        ])
        assert result == {
            "dead_methods": 0,
            "percent_dead_methods": 0.0,
            "dead_methods_details": [],
            "complexity_per_class": {},
            "avg_complexity": 0.0,
        }

    def test_create_empty_with_empty_list(self):
        """Empty metric names list should return empty dict."""
        result = create_empty_metrics_result([])
        assert result == {}

    def test_create_empty_with_average_suffix(self):
        """Metrics ending in _average should get float 0.0."""
        result = create_empty_metrics_result(["complexity_average"])
        assert result == {"complexity_average": 0.0}

    def test_create_empty_case_insensitive(self):
        """Metric name matching should be case-insensitive."""
        result = create_empty_metrics_result(["AVG_Complexity", "Method_COUNT"])
        assert result == {"AVG_Complexity": 0.0, "Method_COUNT": 0}


class TestSafeDivide:
    """Tests for safe_divide() function."""

    def test_safe_divide_normal_division(self):
        """Normal division should work correctly."""
        assert safe_divide(10.0, 2.0) == 5.0

    def test_safe_divide_by_zero_default(self):
        """Division by zero should return default value (0.0)."""
        assert safe_divide(10.0, 0.0) == 0.0

    def test_safe_divide_by_zero_custom_default(self):
        """Division by zero with custom default should return custom value."""
        assert safe_divide(10.0, 0.0, default=100.0) == 100.0

    def test_safe_divide_zero_numerator(self):
        """Zero divided by non-zero should return 0.0."""
        assert safe_divide(0.0, 5.0) == 0.0

    def test_safe_divide_negative_numbers(self):
        """Division with negative numbers should work correctly."""
        assert safe_divide(-10.0, 2.0) == -5.0
        assert safe_divide(10.0, -2.0) == -5.0

    def test_safe_divide_fractional_result(self):
        """Division resulting in fraction should work correctly."""
        assert safe_divide(7.0, 3.0) == pytest.approx(2.333333, rel=1e-5)

    def test_safe_divide_integers_as_floats(self):
        """Integer arguments should work (treated as floats)."""
        assert safe_divide(10, 2) == 5.0


class TestRoundMetrics:
    """Tests for round_metrics() function."""

    def test_round_metrics_default_precision(self):
        """Default precision should round to 2 decimal places."""
        metrics = {"avg": 10.123456, "ratio": 0.456789}
        result = round_metrics(metrics)
        assert result == {"avg": 10.12, "ratio": 0.46}

    def test_round_metrics_custom_precision(self):
        """Custom precision should round to specified places."""
        metrics = {"avg": 10.123456, "ratio": 0.456789}
        result = round_metrics(metrics, precision=3)
        assert result == {"avg": 10.123, "ratio": 0.457}

    def test_round_metrics_preserves_integers(self):
        """Integer values should remain unchanged."""
        metrics = {"max": 20, "min": 5, "avg": 10.5}
        result = round_metrics(metrics)
        assert result == {"max": 20, "min": 5, "avg": 10.5}

    def test_round_metrics_with_keys_to_round(self):
        """Only specified keys should be rounded."""
        metrics = {"avg": 10.123456, "max": 20, "ratio": 0.456789}
        result = round_metrics(metrics, keys_to_round=["avg"])
        assert result == {"avg": 10.12, "max": 20, "ratio": 0.456789}

    def test_round_metrics_with_empty_dict(self):
        """Empty metrics dict should return empty dict."""
        result = round_metrics({})
        assert result == {}

    def test_round_metrics_preserves_non_numeric(self):
        """Non-numeric values should remain unchanged."""
        metrics = {"name": "test", "count": 5, "avg": 10.123}
        result = round_metrics(metrics)
        assert result == {"name": "test", "count": 5, "avg": 10.12}

    def test_round_metrics_with_lists_and_dicts(self):
        """List and dict values should remain unchanged."""
        metrics = {"details": [1, 2, 3], "per_class": {"A": 5}, "avg": 10.123}
        result = round_metrics(metrics)
        assert result == {"details": [1, 2, 3], "per_class": {"A": 5}, "avg": 10.12}

    def test_round_metrics_keys_to_round_empty_list(self):
        """Empty keys_to_round list is falsy so it rounds all floats."""
        metrics = {"avg": 10.123456, "ratio": 0.456789}
        result = round_metrics(metrics, keys_to_round=[])
        assert result == {"avg": 10.12, "ratio": 0.46}

    def test_round_metrics_zero_precision(self):
        """Zero precision should round to integers."""
        metrics = {"avg": 10.7, "ratio": 0.4}
        result = round_metrics(metrics, precision=0)
        assert result == {"avg": 11.0, "ratio": 0.0}


class MockClass:
    """Mock class for testing aggregate_class_metrics."""

    def __init__(self, name: str, method_count: int):
        self.name = name
        self.methods = [None] * method_count  # Just need length


class TestAggregateClassMetrics:
    """Tests for aggregate_class_metrics() function."""

    def test_aggregate_class_metrics_empty_list(self):
        """Empty class list should return all zero values."""
        result = aggregate_class_metrics([], lambda c: len(c.methods), "methods_per_class")
        assert result == {
            "max_methods_per_class": 0,
            "min_methods_per_class": 0,
            "avg_methods_per_class": 0.0,
            "methods_per_class_per_class": {},
        }

    def test_aggregate_class_metrics_single_class(self):
        """Single class should have max=min=avg."""
        classes = [MockClass("ClassA", 5)]
        result = aggregate_class_metrics(classes, lambda c: len(c.methods), "methods_per_class")
        assert result == {
            "max_methods_per_class": 5,
            "min_methods_per_class": 5,
            "avg_methods_per_class": 5.0,
            "methods_per_class_per_class": {"ClassA": 5},
        }

    def test_aggregate_class_metrics_multiple_classes(self):
        """Multiple classes should calculate correct max, min, avg."""
        classes = [
            MockClass("ClassA", 10),
            MockClass("ClassB", 5),
            MockClass("ClassC", 15),
        ]
        result = aggregate_class_metrics(classes, lambda c: len(c.methods), "methods_per_class")
        assert result == {
            "max_methods_per_class": 15,
            "min_methods_per_class": 5,
            "avg_methods_per_class": 10.0,
            "methods_per_class_per_class": {"ClassA": 10, "ClassB": 5, "ClassC": 15},
        }

    def test_aggregate_class_metrics_custom_metric_function(self):
        """Custom metric function should be applied correctly."""
        classes = [
            MockClass("ClassA", 4),
            MockClass("ClassB", 6),
        ]
        # Metric function returns double the method count
        result = aggregate_class_metrics(
            classes,
            lambda c: len(c.methods) * 2,
            "double_methods"
        )
        assert result == {
            "max_double_methods": 12,
            "min_double_methods": 8,
            "avg_double_methods": 10.0,
            "double_methods_per_class": {"ClassA": 8, "ClassB": 12},
        }

    def test_aggregate_class_metrics_fractional_average(self):
        """Average should be rounded to 2 decimal places."""
        classes = [
            MockClass("ClassA", 10),
            MockClass("ClassB", 7),
            MockClass("ClassC", 8),
        ]
        result = aggregate_class_metrics(classes, lambda c: len(c.methods), "methods_per_class")
        assert result["avg_methods_per_class"] == 8.33

    def test_aggregate_class_metrics_all_zeros(self):
        """Classes with zero metric values should work correctly."""
        classes = [
            MockClass("ClassA", 0),
            MockClass("ClassB", 0),
        ]
        result = aggregate_class_metrics(classes, lambda c: len(c.methods), "methods_per_class")
        assert result == {
            "max_methods_per_class": 0,
            "min_methods_per_class": 0,
            "avg_methods_per_class": 0.0,
            "methods_per_class_per_class": {"ClassA": 0, "ClassB": 0},
        }

    def test_aggregate_class_metrics_custom_attribute(self):
        """Should work with any attribute via custom function."""
        class CustomClass:
            def __init__(self, name: str, complexity: float):
                self.name = name
                self.complexity = complexity

        classes = [
            CustomClass("A", 5.5),
            CustomClass("B", 10.2),
            CustomClass("C", 3.1),
        ]
        result = aggregate_class_metrics(classes, lambda c: c.complexity, "complexity_per_class")
        assert result == {
            "max_complexity_per_class": 10.2,
            "min_complexity_per_class": 3.1,
            "avg_complexity_per_class": 6.27,
            "complexity_per_class_per_class": {"A": 5.5, "B": 10.2, "C": 3.1},
        }
