"""
Comprehensive tests for MetricsPipeline.

This module tests the complete metrics pipeline including:
- Dependency resolution and extractor execution
- Error handling for various exception types
- Context management and isolation
- Successful metric calculation and evaluation
- Codebase metrics aggregation
- Configuration validation
- Integration with real extractors
"""

from unittest.mock import Mock, patch
import pytest

from code_analysis.exceptions import ExtractorError
from code_analysis.metrics.pipeline import MetricsPipeline
from code_analysis.metrics.registry import MetricsRegistry
from code_analysis.metrics.models import MetricCalculationError, MetricEvaluation, MetricDistribution
from code_analysis.metrics.extractors import (
    CyclomaticComplexityExtractor,
    LocExtractor,
)
from code_analysis.models import ClassInfo, FunctionInfo


# Mock Extractors for Testing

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


# Test Classes

class TestPipelineBasics:
    """Test basic pipeline functionality."""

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


class TestPipelineDependencyResolution:
    """Test dependency resolution in pipeline."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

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


class TestPipelineExceptionHandling:
    """Test pipeline handling of various exception types."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_extractor_returns_non_dict(self):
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

    def test_extractor_raises_calculation_error(self):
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

    def test_extractor_raises_unexpected_error(self):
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
        """Test handling when extractor raises ImportError."""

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

        assert len(result.errors) >= 1
        assert any("import_error" in err for err in result.errors)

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


class TestPipelineContext:
    """Test context management in pipeline."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_context_isolation(self):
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

    def test_context_includes_file_path_and_project_root(self):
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
        assert result.metrics["received_project_root"] is not None
        assert isinstance(result.metrics["received_project_root"], str)

    def test_context_handles_empty_filepath(self):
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

    def test_project_root_error_handling(self):
        """Test handling when find_project_root raises exception."""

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
            mock_find.side_effect = OSError("Failed to find project root")

            result = self.pipeline.calculate_file_metrics(
                code="",
                classes=[],
                functions=[],
                filepath="/some/path/file.py",
            )

            # Should handle exception gracefully
            assert "simple" in result.metrics
            assert len(result.errors) == 0  # No error added, just logged


class TestPipelineMetricTypes:
    """Test handling of different metric types."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_separates_numeric_and_non_numeric(self):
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


class TestCodebaseMetrics:
    """Test codebase metrics aggregation."""

    def setup_method(self):
        """Create pipeline before each test."""
        self.pipeline = MetricsPipeline()

    def test_empty_list(self):
        """Test calculating codebase metrics with empty file list."""
        result = self.pipeline.calculate_codebase_metrics([])

        assert result.total_files == 0
        assert result.metrics == {}
        assert result.evaluations == []
        assert result.distributions == {}
        assert result.errors == []

    def test_successful_aggregation(self):
        """Test successful aggregation with evaluations."""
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

                # Verify successful aggregation
                assert result.total_files == 2
                assert "total_loc" in result.metrics
                assert "avg_cyclomatic_complexity" in result.metrics
                assert result.metrics["total_loc"] == 250.0
                assert isinstance(result.evaluations, list)
                assert len(result.evaluations) > 0
                assert len(result.errors) == 0
                assert mock_eval.called

    def test_aggregation_failure(self):
        """Test handling when aggregation fails."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
            {"filepath": "b.py", "loc": 150},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = RuntimeError("Aggregation failed")
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) >= 1
            assert any("Failed to aggregate metrics" in err for err in result.errors)
            assert result.total_files == 2
            assert result.metrics == {}

    def test_extractor_error_during_aggregation(self):
        """Test handling ExtractorError during aggregation."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
        ]

        with patch("code_analysis.metrics.aggregator.MetricsAggregator") as mock_agg_class:
            mock_agg_instance = Mock()
            mock_agg_instance.aggregate.side_effect = ExtractorError(
                "Aggregation extractor failed",
                metric_name="test_metric"
            )
            mock_agg_class.return_value = mock_agg_instance

            result = self.pipeline.calculate_codebase_metrics(file_metrics)

            assert len(result.errors) == 1
            assert "Extractor error during aggregation" in result.errors[0]
            assert result.total_files == 1
            assert result.metrics == {}

    def test_value_error_during_aggregation(self):
        """Test handling ValueError during aggregation."""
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

    def test_zero_division_error_during_aggregation(self):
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

    def test_runtime_error_during_aggregation(self):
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

    def test_unexpected_exception_during_aggregation(self):
        """Test handling unexpected exception during aggregation."""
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


class TestPipelineValidation:
    """Test pipeline validation with configuration issues."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_validate_no_issues(self):
        """Test pipeline validation with no issues."""
        MetricsRegistry.register(MockExtractorSimple())

        warnings = self.pipeline.validate_pipeline()

        # Should have no registry warnings
        assert isinstance(warnings, list)

    def test_validate_missing_dependencies(self):
        """Test pipeline validation detects missing dependencies."""
        # Register extractor with unmet dependencies
        MetricsRegistry.register(MockExtractorWithDeps())  # Depends on simple_metric

        warnings = self.pipeline.validate_pipeline()

        assert len(warnings) > 0
        assert any("unregistered metrics" in w.lower() for w in warnings)

    def test_validate_config_load_failure(self):
        """Test pipeline validation when config loading fails."""
        with patch.object(self.pipeline.config_loader, "load", side_effect=RuntimeError("Config error")):
            warnings = self.pipeline.validate_pipeline()

            assert len(warnings) > 0
            assert any("Failed to load configuration" in w for w in warnings)

    def test_validate_empty_metrics_config(self):
        """Test validation warning when no metrics configured."""
        mock_config = Mock()
        mock_config.metrics = {}  # Empty metrics dict

        with patch.object(self.pipeline.config_loader, "load", return_value=mock_config):
            warnings = self.pipeline.validate_pipeline()

            # Should warn about empty metrics configuration
            assert len(warnings) > 0
            assert any("No metrics configured" in w for w in warnings)

    def test_validate_populated_config(self):
        """Test validation with properly configured metrics."""
        mock_config = Mock()
        mock_config.metrics = {
            "loc": Mock(),
            "cyclomatic_complexity": Mock(),
        }

        with patch.object(self.pipeline.config_loader, "load", return_value=mock_config):
            warnings = self.pipeline.validate_pipeline()

            # Should not warn about empty config
            assert not any("No metrics configured" in w for w in warnings)


class TestPipelineIntegration:
    """Integration tests with real extractors."""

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

    def test_basic_calculation(self):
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

    def test_with_classes(self):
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

    def test_empty_code(self):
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


class TestPipelineLanguageContext:
    """Test that pipeline passes language in context to extractors."""

    def setup_method(self):
        """Clear registry and create pipeline before each test."""
        MetricsRegistry.clear()
        self.pipeline = MetricsPipeline()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_language_passed_in_context_from_filepath(self):
        """Test that language is detected from filepath and passed to extractors."""
        # Mock extractor that captures the context
        captured_context = {}

        class LanguageCapturingExtractor:
            name = "language_capturer"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                captured_context.update(context or {})
                return {"captured": True}

        # Register mock extractor
        MetricsRegistry.register(LanguageCapturingExtractor())

        # Run pipeline with Ruby file
        self.pipeline.calculate_file_metrics(
            code='puts "Hello #{name}"',
            classes=[],
            functions=[],
            filepath="test_file.rb",
        )

        # Verify language was passed in context
        assert "language" in captured_context
        assert captured_context["language"] == "ruby"

    def test_language_passed_for_python_file(self):
        """Test language detection for Python files."""
        captured_context = {}

        class LanguageCapturingExtractor:
            name = "language_capturer"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                captured_context.update(context or {})
                return {"captured": True}

        MetricsRegistry.register(LanguageCapturingExtractor())

        self.pipeline.calculate_file_metrics(
            code='def foo(): pass',
            classes=[],
            functions=[],
            filepath="test_file.py",
        )

        assert "language" in captured_context
        assert captured_context["language"] == "python"

    def test_language_passed_for_javascript_file(self):
        """Test language detection for JavaScript files."""
        captured_context = {}

        class LanguageCapturingExtractor:
            name = "language_capturer"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                captured_context.update(context or {})
                return {"captured": True}

        MetricsRegistry.register(LanguageCapturingExtractor())

        self.pipeline.calculate_file_metrics(
            code='const foo = () => {}',
            classes=[],
            functions=[],
            filepath="test_file.js",
        )

        assert "language" in captured_context
        assert captured_context["language"] == "javascript"

    def test_language_unknown_for_missing_filepath(self):
        """Test language is 'unknown' when filepath is not provided."""
        captured_context = {}

        class LanguageCapturingExtractor:
            name = "language_capturer"
            depends_on = []

            def extract(self, code, classes, functions, ast_root=None, context=None):
                captured_context.update(context or {})
                return {"captured": True}

        MetricsRegistry.register(LanguageCapturingExtractor())

        self.pipeline.calculate_file_metrics(
            code='some code',
            classes=[],
            functions=[],
            filepath="",  # Empty filepath
        )

        assert "language" in captured_context
        assert captured_context["language"] == "unknown"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
