"""
Test module for comment density metrics.
Tests measure the ratio of comments to code and identify comment patterns.
"""

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)


def test_comment_density():
    """Test calculation of comment density metrics.
    Verifies detection of different comment styles and density calculation."""

    code = """
    // This is a comment
    class A {
        // Another comment
        void foo() { /* inline comment */ bar(); }
        void bar() { baz(); }
        # Python style comment
        void baz() {}
    }
    """
    metrics = calculate_metrics(code)
    assert "comment_density" in metrics
    assert metrics["comment_density"] > 0
    assert metrics["comment_lines"] == 3  # Only lines starting with // or #
    assert metrics["total_lines"] > 0
