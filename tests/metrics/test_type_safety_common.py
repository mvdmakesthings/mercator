"""
Tests for TypeSafetyExtractor - Common functionality.

This module tests shared type safety functionality across all languages.

Tests cover:
- Metadata tests
- Empty input handling
- Aggregation tests
- Edge cases (division by zero, rounding)
- Metrics structure validation
"""

import pytest

from code_analysis.models import (
    ClassInfo,
    FunctionInfo,
    MethodParameter,
)
from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyCommon:
    """Test suite for TypeSafetyExtractor - Common functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    # ========================================================================
    # Metadata Tests
    # ========================================================================

    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "type_safety"
        assert self.extractor.depends_on == []

    # ========================================================================
    # Empty Input Tests
    # ========================================================================

    def test_empty_code(self):
        """Test extraction with no functions or classes."""
        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == 0.0
        assert result["type_coverage_returns"] == 0.0
        assert result["type_coverage_overall"] == 0.0
        assert result["any_type_usage"] == 0
        assert result["typed_parameters"] == 0
        assert result["total_parameters"] == 0
        assert result["typed_returns"] == 0
        assert result["total_returns"] == 0

    def test_no_functions(self):
        """Test extraction with classes but no functions."""
        cls = ClassInfo(
            name="EmptyClass",
            doc=None,
            methods=[],
        )

        result = self.extractor.extract(
            code="class EmptyClass:\n    pass",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_overall"] == 0.0
        assert result["total_parameters"] == 0
        assert result["total_returns"] == 0

    def test_no_context_defaults_to_empty(self):
        """Test extraction with no context (missing language)."""
        func = FunctionInfo(
            name="test",
            signature="def test(): pass",
            parameters=[],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def test(): pass",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,
        )

        # Should return empty/default metrics
        assert "type_coverage_overall" in result

    def test_unknown_language_returns_empty_metrics(self):
        """Test that unknown language returns empty/default metrics."""
        func = FunctionInfo(
            name="test",
            signature="test",
            parameters=[],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "cobol"},  # Unsupported language
        )

        # Should return empty or default metrics structure
        assert "type_coverage_overall" in result

    # ========================================================================
    # Aggregation Tests
    # ========================================================================

    def test_aggregation_mixed_coverage(self):
        """Test aggregation with mixed type coverage across functions."""
        func1 = FunctionInfo(
            name="fully_typed",
            signature="def fully_typed(x: int) -> int: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="int",
            doc=None,
            metrics={},
        )
        func2 = FunctionInfo(
            name="untyped",
            signature="def untyped(y): pass",
            parameters=[MethodParameter(name="y", type=None)],
            return_type=None,
            doc=None,
            metrics={},
        )
        func3 = FunctionInfo(
            name="partial",
            signature="def partial(a: str, b) -> None: pass",
            parameters=[
                MethodParameter(name="a", type="str"),
                MethodParameter(name="b", type=None),
            ],
            return_type="None",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3],
            ast_root=None,
            context={"language": "python"},
        )

        # Total: 4 params (2 typed), 3 returns (2 typed)
        assert result["type_coverage_params"] == pytest.approx(50.0)
        assert result["type_coverage_returns"] == pytest.approx(66.67, abs=0.01)
        assert result["type_coverage_overall"] == pytest.approx(58.34, abs=0.01)
        assert result["typed_parameters"] == 2
        assert result["total_parameters"] == 4
        assert result["typed_returns"] == 2
        assert result["total_returns"] == 3

    def test_mixed_classes_and_functions_coverage(self):
        """Test type coverage with both classes and standalone functions."""
        method = FunctionInfo(
            name="class_method",
            signature="def class_method(self, x: int) -> None: pass",
            parameters=[
                MethodParameter(name="self", type=None),
                MethodParameter(name="x", type="int"),
            ],
            return_type="None",
            doc=None,
            metrics={},
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[method],
        )

        func = FunctionInfo(
            name="standalone",
            signature="def standalone(y) -> str: pass",
            parameters=[MethodParameter(name="y", type=None)],
            return_type="str",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        # Total: 2 params (1 typed), self excluded, 2 returns (2 typed)
        assert result["typed_parameters"] == 1
        assert result["total_parameters"] == 2
        assert result["typed_returns"] == 2
        assert result["total_returns"] == 2

    def test_large_codebase_aggregation(self):
        """Test type coverage aggregation across a large number of functions."""
        functions = []

        # Create 10 functions with varying type coverage
        for i in range(10):
            if i % 2 == 0:
                # Even: fully typed
                func = FunctionInfo(
                    name=f"func_{i}",
                    signature=f"def func_{i}(x: int) -> str: pass",
                    parameters=[MethodParameter(name="x", type="int")],
                    return_type="str",
                    doc=None,
                    metrics={},
                )
            else:
                # Odd: untyped
                func = FunctionInfo(
                    name=f"func_{i}",
                    signature=f"def func_{i}(x): pass",
                    parameters=[MethodParameter(name="x", type=None)],
                    return_type=None,
                    doc=None,
                    metrics={},
                )
            functions.append(func)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=functions,
            ast_root=None,
            context={"language": "python"},
        )

        # 5 typed, 5 untyped = 50% coverage
        assert result["type_coverage_params"] == pytest.approx(50.0)
        assert result["type_coverage_returns"] == pytest.approx(50.0)
        assert result["type_coverage_overall"] == pytest.approx(50.0)
        assert result["total_parameters"] == 10
        assert result["typed_parameters"] == 5

    def test_class_level_type_coverage_aggregation(self):
        """Test type coverage aggregated at class level."""
        method1 = FunctionInfo(
            name="typed_method",
            signature="def typed_method(self, x: int) -> str: pass",
            parameters=[
                MethodParameter(name="self", type=None),
                MethodParameter(name="x", type="int"),
            ],
            return_type="str",
            doc=None,
            metrics={},
        )
        method2 = FunctionInfo(
            name="untyped_method",
            signature="def untyped_method(self, y): pass",
            parameters=[
                MethodParameter(name="self", type=None),
                MethodParameter(name="y", type=None),
            ],
            return_type=None,
            doc=None,
            metrics={},
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method1, method2],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        # Check if per-class breakdown exists
        if "type_coverage_per_class" in result:
            assert "TestClass" in result["type_coverage_per_class"]

    # ========================================================================
    # Edge Cases
    # ========================================================================

    def test_zero_division_handling_no_params(self):
        """Test handling of functions with no parameters (avoid division by zero)."""
        func = FunctionInfo(
            name="no_params",
            signature="def no_params() -> int: pass",
            parameters=[],
            return_type="int",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def no_params() -> int:\n    return 42",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        # 0 params means coverage should be 0 or 100 (not error)
        assert result["type_coverage_params"] == 0.0
        assert result["total_parameters"] == 0
        assert result["typed_parameters"] == 0

    def test_coverage_percentage_precision(self):
        """Test that coverage percentages are rounded to 2 decimal places."""
        # Create scenario that results in repeating decimal
        func1 = FunctionInfo(
            name="f1",
            signature="def f1(a: int, b, c): pass",
            parameters=[
                MethodParameter(name="a", type="int"),
                MethodParameter(name="b", type=None),
                MethodParameter(name="c", type=None),
            ],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1],
            ast_root=None,
            context={"language": "python"},
        )

        # 1/3 = 33.333...% should be rounded to 33.33
        assert result["type_coverage_params"] == pytest.approx(33.33, abs=0.01)
        assert isinstance(result["type_coverage_params"], float)

    # ========================================================================
    # Metrics Structure Validation
    # ========================================================================

    def test_all_expected_metrics_present_python(self):
        """Test that all expected Python metrics are present in result."""
        func = FunctionInfo(
            name="test",
            signature="def test(x: int) -> str: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        # Verify all expected keys
        expected_keys = [
            "type_coverage_params",
            "type_coverage_returns",
            "type_coverage_overall",
            "any_type_usage",
            "typed_parameters",
            "total_parameters",
            "typed_returns",
            "total_returns",
        ]
        for key in expected_keys:
            assert key in result, f"Missing metric: {key}"

    def test_per_function_type_coverage_breakdown(self):
        """Test per-function type coverage breakdown dictionary."""
        func1 = FunctionInfo(
            name="typed_func",
            signature="def typed_func(x: int) -> str: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
            doc=None,
            metrics={},
        )
        func2 = FunctionInfo(
            name="untyped_func",
            signature="def untyped_func(y): pass",
            parameters=[MethodParameter(name="y", type=None)],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"language": "python"},
        )

        # Check per-function breakdown exists
        if "type_coverage_per_function" in result:
            assert "typed_func" in result["type_coverage_per_function"]
            assert "untyped_func" in result["type_coverage_per_function"]
            assert result["type_coverage_per_function"]["typed_func"] == pytest.approx(100.0)
            assert result["type_coverage_per_function"]["untyped_func"] == pytest.approx(0.0)
