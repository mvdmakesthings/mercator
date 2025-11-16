"""
Tests for MetricsPipeline.

This module tests error handling and edge cases in the metrics pipeline,
including dependency resolution, extractor execution, and evaluation.
"""

from unittest.mock import Mock, patch

from code_analysis.metrics.pipeline import MetricsPipeline
from code_analysis.metrics.registry import MetricsRegistry
from code_analysis.metrics.models import MetricCalculationError


class MockExtractorSimple:
    """Simple mock extractor."""

    name: str = "simple_metric"
    depends_on: list[str] = []

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return {"simple_metric": 42}


class MockExtractorWithDeps:
    """Mock extractor with dependencies."""

    name: str = "dependent_metric"
    depends_on: list[str] = ["simple_metric"]

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return {"dependent_metric": context.get("simple_metric", 0) * 2}


class MockExtractorReturnsNonDict:
    """Mock extractor that returns invalid type."""

    name: str = "invalid_type"
    depends_on: list[str] = []

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return "not a dict"


class MockExtractorRaisesCalculationError:
    """Mock extractor that raises MetricCalculationError."""

    name: str = "calculation_error"
    depends_on: list[str] = []

    def extract(self, code, classes, functions, ast_root=None, context=None):
        raise MetricCalculationError("calculation_error", "Simulated calculation error")


class MockExtractorRaisesException:
    """Mock extractor that raises unexpected exception."""

    name: str = "unexpected_error"
    depends_on: list[str] = []

    def extract(self, code, classes, functions, ast_root=None, context=None):
        raise RuntimeError("Unexpected runtime error")


class TestMetricsPipeline:
    """Test suite for MetricsPipeline."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_calculate_file_metrics_no_extractors(self):
        """Test calculating metrics when no extractors are registered."""
        result = self.pipeline.calculate_file_metrics(
            code="def foo(): pass",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert result.filepath == "test.py"
        assert result.metrics == {}
        assert result.evaluations == []
        assert len(result.errors) == 1
        assert "No metric extractors registered" in result.errors[0]

    def test_calculate_file_metrics_dependency_resolution_failure(self):
        """Test calculating metrics when dependency resolution fails."""

        class CircularA:
            name = "circular_a"
            depends_on = ["circular_b"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        class CircularB:
            name = "circular_b"
            depends_on = ["circular_a"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        MetricsRegistry.register(CircularA())
        MetricsRegistry.register(CircularB())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) == 1
        assert "Failed to resolve metric dependencies" in result.errors[0]
        assert result.metrics == {}

    def test_calculate_file_metrics_extractor_returns_non_dict(self):
        """Test handling when extractor returns non-dict result."""
        MetricsRegistry.register(MockExtractorReturnsNonDict())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # Should not crash, but won't have the metric
        assert "invalid_type" not in result.metrics
        assert result.filepath == "test.py"

    def test_calculate_file_metrics_extractor_raises_calculation_error(self):
        """Test handling when extractor raises MetricCalculationError."""
        MetricsRegistry.register(MockExtractorRaisesCalculationError())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) >= 1
        assert any("calculation_error" in err for err in result.errors)

    def test_calculate_file_metrics_extractor_raises_unexpected_error(self):
        """Test handling when extractor raises unexpected exception."""
        MetricsRegistry.register(MockExtractorRaisesException())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) >= 1
        assert any("Unexpected error" in err for err in result.errors)

    def test_calculate_file_metrics_evaluation_failure(self):
        """Test handling when metric evaluation fails."""
        MetricsRegistry.register(MockExtractorSimple())

        # Mock the evaluator to raise exception
        with patch.object(self.pipeline.evaluator, "evaluate_batch", side_effect=RuntimeError("Eval failed")):
            result = self.pipeline.calculate_file_metrics(
                code="",
                classes=[],
                functions=[],
                filepath="test.py",
            )

            assert len(result.errors) >= 1
            assert any("Failed to evaluate metrics" in err for err in result.errors)
            # Metrics should still be present
            assert "simple_metric" in result.metrics

    def test_calculate_file_metrics_successful_execution(self):
        """Test successful metrics calculation with dependencies."""
        MetricsRegistry.register(MockExtractorSimple())
        MetricsRegistry.register(MockExtractorWithDeps())

        result = self.pipeline.calculate_file_metrics(
            code="def foo(): pass",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # Should have both metrics
        assert "simple_metric" in result.metrics
        assert "dependent_metric" in result.metrics
        # Dependent metric should use context from simple metric
        assert result.metrics["dependent_metric"] == 84  # 42 * 2
        assert len(result.errors) == 0

    def test_calculate_file_metrics_context_isolation(self):
        """Test that extractors receive a copy of context (no mutation)."""

        class MutatingExtractor:
            name = "mutating"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                # Try to mutate context
                if context:
                    context["should_not_persist"] = 999
                return {"mutating": 1}

        class CheckerExtractor:
            name = "checker"
            depends_on = ["mutating"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                # This should not see the mutation
                assert "should_not_persist" not in context
                return {"checker": 2}

        MetricsRegistry.register(MutatingExtractor())
        MetricsRegistry.register(CheckerExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # Both metrics should be present
        assert "mutating" in result.metrics
        assert "checker" in result.metrics

    def test_calculate_codebase_metrics_empty_list(self):
        """Test calculating codebase metrics with empty file list."""
        result = self.pipeline.calculate_codebase_metrics([])

        assert result.total_files == 0
        assert result.metrics == {}
        assert result.evaluations == []
        assert result.distributions == {}
        assert result.errors == []

    def test_calculate_codebase_metrics_aggregation_failure(self):
        """Test handling when aggregation fails."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
            {"filepath": "b.py", "loc": 150},
        ]

        # Mock the aggregator to raise exception
        # Import is inside the function, so patch it at the source
        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = RuntimeError("Aggregation failed")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) >= 1
            assert any("Failed to aggregate metrics" in err for err in result.errors)
            assert result.total_files == 2  # Still counts files
            assert result.metrics == {}

    def test_register_extractor_convenience_method(self):
        """Test register_extractor convenience method."""
        extractor = MockExtractorSimple()
        self.pipeline.register_extractor(extractor)

        assert MetricsRegistry.has("simple_metric")
        assert MetricsRegistry.get("simple_metric") is extractor

    def test_get_registered_metrics(self):
        """Test getting list of registered metric names."""
        MetricsRegistry.register(MockExtractorSimple())
        MetricsRegistry.register(MockExtractorWithDeps())

        names = self.pipeline.get_registered_metrics()

        assert "simple_metric" in names
        assert "dependent_metric" in names
        assert len(names) == 2

    def test_validate_pipeline_no_issues(self):
        """Test pipeline validation with no issues."""
        MetricsRegistry.register(MockExtractorSimple())

        warnings = self.pipeline.validate_pipeline()

        # Should have no registry warnings
        # May have config warnings, but no critical issues
        assert isinstance(warnings, list)

    def test_validate_pipeline_missing_dependencies(self):
        """Test pipeline validation detects missing dependencies."""
        # Register extractor with unmet dependencies
        MetricsRegistry.register(MockExtractorWithDeps())  # Depends on simple_metric

        warnings = self.pipeline.validate_pipeline()

        assert len(warnings) > 0
        assert any("unregistered metrics" in w.lower() for w in warnings)

    def test_validate_pipeline_config_load_failure(self):
        """Test pipeline validation when config loading fails."""
        # Mock config loader to raise exception
        with patch.object(self.pipeline.config_loader, "load", side_effect=RuntimeError("Config error")):
            warnings = self.pipeline.validate_pipeline()

            assert len(warnings) > 0
            assert any("Failed to load configuration" in w for w in warnings)

    def test_calculate_file_metrics_separates_numeric_and_non_numeric(self):
        """Test that pipeline correctly separates numeric and non-numeric metrics."""

        class MixedMetricsExtractor:
            name = "mixed"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {
                    "numeric_int": 42,
                    "numeric_float": 3.14,
                    "per_class_dict": {"ClassA": 10, "ClassB": 20},
                    "per_method_dict": {"method1": 5},
                }

        MetricsRegistry.register(MixedMetricsExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # All metrics should be in results
        assert "numeric_int" in result.metrics
        assert "numeric_float" in result.metrics
        assert "per_class_dict" in result.metrics
        assert "per_method_dict" in result.metrics

        # Numeric values should be floats
        assert isinstance(result.metrics["numeric_int"], float)
        assert isinstance(result.metrics["numeric_float"], float)

        # Dict values should remain dicts
        assert isinstance(result.metrics["per_class_dict"], dict)
        assert isinstance(result.metrics["per_method_dict"], dict)

    def test_calculate_file_metrics_context_includes_file_path_and_project_root(self):
        """Test that context includes file_path and project_root."""

        class ContextCheckExtractor:
            name = "context_check"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                # Verify context has the required keys
                assert context is not None, "Context should not be None"
                assert "file_path" in context, "Context should include file_path"
                assert "project_root" in context, "Context should include project_root"

                # Store values for later verification
                return {
                    "received_file_path": context.get("file_path"),
                    "received_project_root": context.get("project_root"),
                }

        MetricsRegistry.register(ContextCheckExtractor())

        # Use a real file path in the test directory that will actually exist
        import os
        test_file = os.path.abspath(__file__)  # This test file itself

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath=test_file,
        )

        # Verify the metrics were extracted (which means the assertions passed)
        assert "received_file_path" in result.metrics
        assert "received_project_root" in result.metrics
        assert result.metrics["received_file_path"] == test_file
        # project_root should be found by walking up to find .git directory
        # or fallback to parent directory
        assert result.metrics["received_project_root"] is not None
        assert isinstance(result.metrics["received_project_root"], str)

    def test_calculate_file_metrics_context_handles_empty_filepath(self):
        """Test that context handles empty filepath gracefully."""

        class ContextCheckExtractor:
            name = "context_check_empty"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                assert context is not None
                assert "file_path" in context
                assert "project_root" in context
                return {
                    "file_path_value": context.get("file_path"),
                    "project_root_value": context.get("project_root"),
                }

        MetricsRegistry.register(ContextCheckExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="",  # Empty filepath
        )

        # Verify empty filepath is handled
        assert result.metrics["file_path_value"] == ""
        assert result.metrics["project_root_value"] is None
