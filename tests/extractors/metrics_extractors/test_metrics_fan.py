"""
Test module for fan-in and fan-out metrics.
Tests measure method calls into and out of classes/methods.
"""

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)


def test_fan_in_out():
    """Test calculation of fan-in and fan-out metrics.
    Verifies detection of method calls and dependencies between classes."""

    code = """
    class A {
        void foo() { bar(); }
        void bar() { baz(); }
        void baz() {}
    }
    class B {
        void qux() { foo(); }
        void foo() {}
    }
    """
    metrics = calculate_metrics(code)
    assert "max_fan_in" in metrics
    assert "avg_fan_in" in metrics
    assert "max_fan_out" in metrics
    assert "avg_fan_out" in metrics
    assert metrics["max_fan_in"] > 0
    assert metrics["max_fan_out"] > 0
