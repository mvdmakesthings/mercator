"""
Test module for code duplication metrics.
Tests identify and measure duplicate code fragments.
"""

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)


def test_duplication():
    """Test detection of duplicated code fragments.
    Verifies both line count and ratio metrics for duplicate code."""

    code = """
    class A {
        void foo() { bar(); }
        void baz() { bar(); }
        void baz() { bar(); }
    }
    """
    metrics = calculate_metrics(code)
    assert "duplicated_lines" in metrics
    assert "duplication_ratio" in metrics
    assert metrics["duplicated_lines"] > 0
    assert metrics["duplication_ratio"] > 0
