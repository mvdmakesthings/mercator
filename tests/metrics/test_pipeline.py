"""
Comprehensive tests for MetricsPipeline to achieve 90%+ coverage.

This module focuses on edge cases and error paths not covered by
test_metrics_pipeline.py, including:
- Extractor not found scenarios
- Specific exception types (ImportError, ValueError, etc.)
- Successful codebase metrics aggregation
- ExtractorError in aggregation
- Empty metrics configuration
"""

from unittest.mock import Mock, patch, MagicMock
import pytest

from code_analysis.exceptions import ExtractorError
from code_analysis.metrics.pipeline import MetricsPipeline
from code_analysis.metrics.registry import MetricsRegistry
from code_analysis.metrics.models import MetricCalculationError, MetricEvaluation


class TestPipelineExtractorNotFound:
    """Test pipeline behavior when extractor is not found."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_extractor_not_found_during_execution(self):
        """Test handling when extractor disappears after resolution."""
        # This tests line 170-171: extractor = None case

        class TemporaryExtractor:
            name = "temp_metric"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {"temp_metric": 1}

        # Register extractor
        extractor_instance = TemporaryExtractor()
        MetricsRegistry.register(extractor_instance)

        # Mock resolve_order to return a metric name that won't be found
        with patch.object(MetricsRegistry, "resolve_order", return_value=["temp_metric", "nonexistent_metric"]):
            with patch.object(MetricsRegistry, "get") as mock_get:
                # First call returns the real extractor, second returns None
                mock_get.side_effect = [extractor_instance, None]

                result = self.pipeline.calculate_file_metrics(
                    code="",
                    classes=[],
                    functions=[],
                    filepath="test.py",
                )

                # Should have the first metric but not the nonexistent one
                assert "temp_metric" in result.metrics
                assert "nonexistent_metric" not in result.metrics


class TestPipelineSpecificExceptions:
    """Test pipeline handling of specific exception types."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_extractor_raises_value_error(self):
        """Test handling when extractor raises ValueError."""

        class ValueErrorExtractor:
            name = "value_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise ValueError("Invalid value encountered")

        MetricsRegistry.register(ValueErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # Should wrap ValueError in ExtractorError
        assert len(result.errors) >= 1
        assert any("value_error" in err for err in result.errors)

    def test_extractor_raises_type_error(self):
        """Test handling when extractor raises TypeError."""

        class TypeErrorExtractor:
            name = "type_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise TypeError("Type mismatch in calculation")

        MetricsRegistry.register(TypeErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) >= 1
        assert any("type_error" in err for err in result.errors)

    def test_extractor_raises_key_error(self):
        """Test handling when extractor raises KeyError."""

        class KeyErrorExtractor:
            name = "key_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise KeyError("missing_key")

        MetricsRegistry.register(KeyErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) >= 1
        assert any("key_error" in err for err in result.errors)

    def test_extractor_raises_attribute_error(self):
        """Test handling when extractor raises AttributeError."""

        class AttributeErrorExtractor:
            name = "attribute_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise AttributeError("object has no attribute 'foo'")

        MetricsRegistry.register(AttributeErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        assert len(result.errors) >= 1
        assert any("attribute_error" in err for err in result.errors)

    def test_extractor_raises_import_error(self):
        """Test handling when extractor raises ImportError (line 190)."""

        class ImportErrorExtractor:
            name = "import_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise ImportError("Missing required dependency")

        MetricsRegistry.register(ImportErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # Should wrap ImportError in ExtractorError
        assert len(result.errors) >= 1
        assert any("import_error" in err for err in result.errors)

    def test_extractor_raises_metric_calculation_error(self):
        """Test handling of MetricCalculationError (lines 210-212)."""

        class CalculationErrorExtractor:
            name = "calculation_error"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                raise MetricCalculationError(
                    metric_name="calculation_error",
                    message="Calculation failed due to invalid input"
                )

        MetricsRegistry.register(CalculationErrorExtractor())

        result = self.pipeline.calculate_file_metrics(
            code="",
            classes=[],
            functions=[],
            filepath="test.py",
        )

        # MetricCalculationError should be caught and added to errors
        assert len(result.errors) >= 1
        assert any("calculation_error" in err for err in result.errors)
        assert any("Calculation failed" in err for err in result.errors)


class TestCodebaseMetricsSuccess:
    """Test successful codebase metrics aggregation (lines 303-309)."""

    def setup_method(self):
        """Create pipeline before each test."""
        self.pipeline = MetricsPipeline()

    def test_calculate_codebase_metrics_successful_aggregation(self):
        """Test successful aggregation with evaluations (lines 303-309)."""
        file_metrics = [
            {
                "filepath": "a.py",
                "loc": 100,
                "sloc": 80,
                "cyclomatic_complexity": 5,
            },
            {
                "filepath": "b.py",
                "loc": 150,
                "sloc": 120,
                "cyclomatic_complexity": 8,
            },
        ]

        # Mock both aggregator and evaluator to verify the success path executes
        from code_analysis.metrics.models import MetricDistribution

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.return_value = {
                "metrics": {
                    "total_loc": 250.0,
                    "avg_cyclomatic_complexity": 6.5,
                },
                "distributions": {
                    "loc": MetricDistribution(
                        metric_name="loc",
                        min=100.0,
                        max=150.0,
                        mean=125.0,
                        median=125.0,
                        p75=137.5,
                        p90=145.0,
                        p95=147.5,
                        std_dev=25.0
                    )
                }
            }
            mock_agg_class.return_value = mock_agg_instance

            # Mock the evaluator to return some evaluations
            with patch.object(self.pipeline.evaluator, "evaluate_batch") as mock_eval:
                mock_eval.return_value = [
                    MetricEvaluation(
                        name="total_loc",
                        value=250.0,
                        severity="normal",
                        within_bounds=True
                    ),
                ]

                result = self.pipeline.calculate_codebase_metrics(file_metrics)

                # Verify successful aggregation (lines 303-309 executed)
                assert result.total_files == 2
                assert "total_loc" in result.metrics
                assert "avg_cyclomatic_complexity" in result.metrics
                assert result.metrics["total_loc"] == 250.0
                assert isinstance(result.evaluations, list)
                assert len(result.evaluations) > 0  # Has evaluations from mock
                assert len(result.errors) == 0
                # Verify evaluator was called (key line 304-307)
                assert mock_eval.called

    def test_calculate_codebase_metrics_with_extractor_error(self):
        """Test handling ExtractorError during aggregation (lines 319-321)."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        # Mock aggregator to raise ExtractorError
        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = ExtractorError(
                "Aggregation extractor failed",
                metric_name="test_metric"
            )
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            # Should handle ExtractorError gracefully
            assert len(result.errors) == 1
            assert "Extractor error during aggregation" in result.errors[0]
            assert result.total_files == 1
            assert result.metrics == {}

    def test_calculate_codebase_metrics_with_value_error(self):
        """Test handling ValueError during aggregation (lines 329-345)."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = ValueError("Invalid metric value")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) == 1
            assert "Failed to aggregate metrics" in result.errors[0]
            assert "Invalid metric value" in result.errors[0]

    def test_calculate_codebase_metrics_with_zero_division_error(self):
        """Test handling ZeroDivisionError during aggregation."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = ZeroDivisionError("Division by zero")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) == 1
            assert "Failed to aggregate metrics" in result.errors[0]

    def test_calculate_codebase_metrics_with_runtime_error(self):
        """Test handling RuntimeError during aggregation."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = RuntimeError("Runtime failure")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) == 1
            assert "Failed to aggregate metrics" in result.errors[0]

    def test_calculate_codebase_metrics_with_unexpected_exception(self):
        """Test handling unexpected exception during aggregation (lines 347-353)."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            # Use an exception type not in the specific catches
            mock_agg_instance.aggregate.side_effect = MemoryError("Out of memory")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) == 1
            assert "Unexpected error during aggregation" in result.errors[0]
            assert result.total_files == 1


class TestValidatePipelineConfiguration:
    """Test pipeline validation with configuration issues."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_validate_pipeline_with_empty_metrics_config(self):
        """Test validation warning when no metrics configured (line 404)."""
        # Mock config loader to return empty metrics
        mock_config = Mock()
        mock_config.metrics = {}  # Empty metrics dict

        with patch.object(self.pipeline.config_loader, "load", return_value=mock_config):
            warnings = self.pipeline.validate_pipeline()

            # Should warn about empty metrics configuration
            assert len(warnings) > 0
            assert any("No metrics configured" in w for w in warnings)

    def test_validate_pipeline_with_populated_config(self):
        """Test validation with properly configured metrics."""
        # Mock config loader to return populated config
        mock_config = Mock()
        mock_config.metrics = {
            "loc": Mock(),
            "cyclomatic_complexity": Mock(),
        }

        with patch.object(self.pipeline.config_loader, "load", return_value=mock_config):
            warnings = self.pipeline.validate_pipeline()

            # Should not warn about empty config
            # (may have other warnings from registry validation)
            assert not any("No metrics configured" in w for w in warnings)


class TestProjectRootErrorHandling:
    """Test find_project_root error handling in calculate_file_metrics."""

    def setup_method(self):
        """Create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_calculate_file_metrics_handles_project_root_exception(self):
        """Test handling when find_project_root raises exception (lines 130-132)."""

        class SimpleExtractor:
            name = "simple"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                # Verify project_root is None when exception occurs
                assert context.get("project_root") is None
                return {"simple": 1}

        MetricsRegistry.register(SimpleExtractor())

        # Mock find_project_root to raise exception
        with patch("code_analysis.metrics.pipeline.find_project_root") as mock_find:
            mock_find.side_effect = Exception("Failed to find project root")

            result = self.pipeline.calculate_file_metrics(
                code="",
                classes=[],
                functions=[],
                filepath="/some/path/file.py",
            )

            # Should handle exception gracefully
            assert "simple" in result.metrics
            # project_root should be None in context (verified in extractor)
            assert len(result.errors) == 0  # No error added, just logged
