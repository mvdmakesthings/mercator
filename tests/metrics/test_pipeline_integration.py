"""
Integration tests for the metrics pipeline.

These tests validate that the complete metrics system works end-to-end,
from registration through calculation to evaluation.
"""

import pytest

from code_analysis.metrics import (
    MetricsPipeline,
    MetricsRegistry,
)
from code_analysis.metrics.extractors import (
    CyclomaticComplexityExtractor,
    LocExtractor,
)
from code_analysis.models import ClassInfo, FunctionInfo


class TestMetricsPipelineIntegration:
    """Integration tests for the metrics pipeline."""

    def setup_method(self):
        """Set up test fixtures."""
        # Clear registry before each test
        MetricsRegistry.clear()

        # Register test extractors
        MetricsRegistry.register(LocExtractor())
        MetricsRegistry.register(CyclomaticComplexityExtractor())

    def teardown_method(self):
        """Clean up after tests."""
        MetricsRegistry.clear()

    def test_pipeline_basic_calculation(self):
        """Test basic metric calculation through pipeline."""
        code = """
def simple_function():
    x = 1
    return x

def another_function():
    if x > 0:
        return True
    return False
"""

        functions = [
            FunctionInfo(
                name="simple_function",
                signature="simple_function()",
                doc=None,
                metrics={"cyclomatic_complexity": 1},
            ),
            FunctionInfo(
                name="another_function",
                signature="another_function()",
                doc=None,
                metrics={"cyclomatic_complexity": 2},
            ),
        ]

        pipeline = MetricsPipeline()
        result = pipeline.calculate_file_metrics(
            code=code,
            classes=[],
            functions=functions,
            filepath="test.py",
        )

        # Verify LOC metrics
        assert "loc" in result.metrics
        assert result.metrics["loc"] > 0
        assert "sloc" in result.metrics

        # Verify cyclomatic complexity metrics
        assert "max_cyclomatic_complexity" in result.metrics
        assert "avg_cyclomatic_complexity" in result.metrics

        # Verify no errors
        assert len(result.errors) == 0

    def test_pipeline_with_classes(self):
        """Test pipeline with class methods."""
        code = """
class MyClass:
    def method_one(self):
        pass

    def method_two(self):
        if condition:
            do_something()
"""

        classes = [
            ClassInfo(
                name="MyClass",
                doc=None,
                methods=[
                    FunctionInfo(
                        name="method_one",
                        signature="method_one(self)",
                        doc=None,
                        metrics={"cyclomatic_complexity": 1},
                    ),
                    FunctionInfo(
                        name="method_two",
                        signature="method_two(self)",
                        doc=None,
                        metrics={"cyclomatic_complexity": 2},
                    ),
                ],
            )
        ]

        pipeline = MetricsPipeline()
        result = pipeline.calculate_file_metrics(
            code=code,
            classes=classes,
            functions=[],
            filepath="test.py",
        )

        # Verify metrics calculated
        assert "max_cyclomatic_complexity" in result.metrics
        assert result.metrics["max_cyclomatic_complexity"] == 2

        assert "cyclomatic_complexity_per_class" in result.metrics
        assert "MyClass" in result.metrics["cyclomatic_complexity_per_class"]

    def test_pipeline_empty_code(self):
        """Test pipeline handles empty code gracefully."""
        pipeline = MetricsPipeline()
        result = pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="empty.py",
        )

        # Should return zero values, not errors
        assert result.metrics["loc"] == 0
        assert result.metrics["sloc"] == 0

    def test_codebase_aggregation(self):
        """Test aggregation of file metrics to codebase metrics."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100, "sloc": 80},
            {"filepath": "b.py", "loc": 150, "sloc": 120},
            {"filepath": "c.py", "loc": 200, "sloc": 160},
        ]

        pipeline = MetricsPipeline()
        result = pipeline.calculate_codebase_metrics(file_metrics)

        # Verify aggregation
        assert result.total_files == 3
        assert "total_loc" in result.metrics
        assert result.metrics["total_loc"] == 450
        assert "avg_loc" in result.metrics
        assert result.metrics["avg_loc"] == 150

    def test_pipeline_validation(self):
        """Test pipeline validation catches issues."""
        pipeline = MetricsPipeline()
        warnings = pipeline.validate_pipeline()

        # With extractors registered, should have minimal warnings
        # (may have config warnings if metricsConfig.json not found)
        assert isinstance(warnings, list)

    def test_metric_evaluation(self):
        """Test that metrics are properly evaluated."""
        code = "def foo(): pass"
        functions = [
            FunctionInfo(
                name="foo",
                signature="foo()",
                doc=None,
                metrics={"cyclomatic_complexity": 1},
            )
        ]

        pipeline = MetricsPipeline()
        result = pipeline.calculate_file_metrics(
            code=code,
            classes=[],
            functions=functions,
            filepath="test.py",
        )

        # Should have evaluations
        assert len(result.evaluations) > 0

        # Each evaluation should have required fields
        for evaluation in result.evaluations:
            assert hasattr(evaluation, "name")
            assert hasattr(evaluation, "value")
            assert hasattr(evaluation, "severity")
            assert hasattr(evaluation, "within_bounds")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
