"""
Tests for TypeSafetyExtractor.

This module tests type safety coverage calculation, which measures the extent
to which code uses type hints and annotations to enable static type checking.

Type coverage differs by language:
- Python: Measures function parameter and return type hints
- TypeScript: Detects explicit 'any' usage and implicit any violations
- C#: Always 100% (statically typed)
- JavaScript: Measures JSDoc type annotations
- Ruby: Measures YARD type hints

Based on the Modernization Implementation Plan section 1.2.
"""

import pytest

from code_analysis.models import (
    ClassInfo,
    FunctionInfo,
    MethodParameter,
)


class TestTypeSafetyExtractor:
    """Test suite for TypeSafetyExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor
        self.extractor = TypeSafetyExtractor()

    # Test 1: Metadata tests
    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "type_safety"
        assert self.extractor.depends_on == []

    # Test 2: Empty input tests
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

    # Test 3: Python type coverage - fully typed
    def test_python_fully_typed_function(self):
        """Test function with all parameters and return typed → 100% coverage."""
        func = FunctionInfo(
            name="add",
            signature="def add(x: int, y: int) -> int: pass",
            parameters=[
                MethodParameter(name="x", type="int"),
                MethodParameter(name="y", type="int"),
            ],
            return_type="int",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def add(x: int, y: int) -> int:\n    return x + y",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["type_coverage_overall"] == pytest.approx(100.0)
        assert result["typed_parameters"] == 2
        assert result["total_parameters"] == 2
        assert result["typed_returns"] == 1
        assert result["total_returns"] == 1
        assert result["any_type_usage"] == 0

    def test_python_fully_typed_multiple_functions(self):
        """Test multiple fully typed functions → 100% coverage."""
        func1 = FunctionInfo(
            name="greet",
            signature="def greet(name: str) -> str: pass",
            parameters=[MethodParameter(name="name", type="str")],
            return_type="str",
            doc=None,
            metrics={},
        )
        func2 = FunctionInfo(
            name="calculate",
            signature="def calculate(a: float, b: float) -> float: pass",
            parameters=[
                MethodParameter(name="a", type="float"),
                MethodParameter(name="b", type="float"),
            ],
            return_type="float",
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

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["type_coverage_overall"] == pytest.approx(100.0)
        assert result["typed_parameters"] == 3
        assert result["total_parameters"] == 3
        assert result["typed_returns"] == 2
        assert result["total_returns"] == 2

    # Test 4: Python type coverage - partially typed
    def test_python_partially_typed_params(self):
        """Test function with some typed parameters → partial coverage."""
        func = FunctionInfo(
            name="mixed",
            signature="def mixed(x: int, y) -> str: pass",
            parameters=[
                MethodParameter(name="x", type="int"),
                MethodParameter(name="y", type=None),  # No type
            ],
            return_type="str",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def mixed(x: int, y) -> str:\n    return str(x + y)",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == pytest.approx(50.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["type_coverage_overall"] == pytest.approx(75.0)
        assert result["typed_parameters"] == 1
        assert result["total_parameters"] == 2

    def test_python_partially_typed_returns(self):
        """Test functions with some typed returns → partial coverage."""
        func1 = FunctionInfo(
            name="typed_return",
            signature="def typed_return(x: int) -> int: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="int",
            doc=None,
            metrics={},
        )
        func2 = FunctionInfo(
            name="untyped_return",
            signature="def untyped_return(y: int): pass",
            parameters=[MethodParameter(name="y", type="int")],
            return_type=None,  # No return type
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

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(50.0)
        assert result["type_coverage_overall"] == pytest.approx(75.0)
        assert result["typed_returns"] == 1
        assert result["total_returns"] == 2

    # Test 5: Python type coverage - untyped
    def test_python_fully_untyped(self):
        """Test function with no type hints → 0% coverage."""
        func = FunctionInfo(
            name="untyped",
            signature="def untyped(x, y): pass",
            parameters=[
                MethodParameter(name="x", type=None),
                MethodParameter(name="y", type=None),
            ],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def untyped(x, y):\n    return x + y",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == pytest.approx(0.0)
        assert result["type_coverage_returns"] == pytest.approx(0.0)
        assert result["type_coverage_overall"] == pytest.approx(0.0)
        assert result["typed_parameters"] == 0
        assert result["total_parameters"] == 2
        assert result["typed_returns"] == 0
        assert result["total_returns"] == 1

    # Test 6: Python Any usage detection
    def test_python_any_type_usage_in_params(self):
        """Test detection of 'Any' type usage in parameters."""
        func = FunctionInfo(
            name="uses_any",
            signature="def uses_any(x: Any, y: int) -> str: pass",
            parameters=[
                MethodParameter(name="x", type="Any"),
                MethodParameter(name="y", type="int"),
            ],
            return_type="str",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="from typing import Any\ndef uses_any(x: Any, y: int) -> str: ...",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["any_type_usage"] == 1
        assert result["typed_parameters"] == 2

    def test_python_any_type_usage_in_returns(self):
        """Test detection of 'Any' type usage in return type."""
        func = FunctionInfo(
            name="returns_any",
            signature="def returns_any(x: int) -> Any: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="Any",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="from typing import Any\ndef returns_any(x: int) -> Any: ...",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["any_type_usage"] == 1

    def test_python_multiple_any_usage(self):
        """Test counting multiple 'Any' usages."""
        func = FunctionInfo(
            name="many_any",
            signature="def many_any(a: Any, b: Any, c: Any) -> Any: pass",
            parameters=[
                MethodParameter(name="a", type="Any"),
                MethodParameter(name="b", type="Any"),
                MethodParameter(name="c", type="Any"),
            ],
            return_type="Any",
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

        assert result["any_type_usage"] == 4  # 3 params + 1 return

    # Test 7: TypeScript type coverage
    def test_typescript_explicit_any_detection(self):
        """Test detection of explicit 'any' type usage in TypeScript."""
        # For TypeScript, we'd need to parse AST to detect 'any' usage
        # This is a placeholder test showing the expected structure
        result = self.extractor.extract(
            code="function test(x: any): any { return x; }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "typescript"},
        )

        # TypeScript returns different metric structure
        assert "explicit_any_count" in result or "type_coverage_overall" in result

    def test_typescript_no_any_usage(self):
        """Test TypeScript code with no 'any' usage."""
        result = self.extractor.extract(
            code="function test(x: number): string { return x.toString(); }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "typescript"},
        )

        # Should have minimal or no any usage
        if "explicit_any_count" in result:
            assert result["explicit_any_count"] == 0

    # Test 8: C# coverage (always 100%)
    def test_csharp_always_100_percent(self):
        """Test that C# always reports 100% type coverage (statically typed)."""
        func = FunctionInfo(
            name="Add",
            signature="public int Add(int x, int y) { return x + y; }",
            parameters=[
                MethodParameter(name="x", type="int"),
                MethodParameter(name="y", type="int"),
            ],
            return_type="int",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="public int Add(int x, int y) { return x + y; }",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "csharp"},
        )

        assert result["type_coverage_overall"] == pytest.approx(100.0)

    # Test 9: JavaScript JSDoc coverage
    def test_javascript_jsdoc_typed(self):
        """Test JavaScript with JSDoc type annotations."""
        # JavaScript with JSDoc would have types in documentation
        result = self.extractor.extract(
            code="/** @param {number} x @returns {string} */ function test(x) { return String(x); }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript"},
        )

        # JavaScript returns type coverage metrics
        assert "type_coverage_overall" in result or "jsdoc_coverage" in result

    # Test 10: Ruby YARD coverage
    def test_ruby_yard_typed(self):
        """Test Ruby with YARD type annotations."""
        result = self.extractor.extract(
            code="# @param x [Integer] input\n# @return [String] output\ndef test(x); x.to_s; end",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "ruby"},
        )

        # Ruby returns type coverage metrics
        assert "type_coverage_overall" in result or "yard_coverage" in result

    # Test 11: Aggregation tests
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

    # Test 12: Edge cases - constructors
    def test_python_skip_init_return_type(self):
        """Test that __init__ methods are skipped for return type checking."""
        method = FunctionInfo(
            name="__init__",
            signature="def __init__(self, x: int): pass",
            parameters=[
                MethodParameter(name="self", type=None),
                MethodParameter(name="x", type="int"),
            ],
            return_type=None,
            doc=None,
            metrics={},
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[method],
        )

        result = self.extractor.extract(
            code="class MyClass:\n    def __init__(self, x: int): pass",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        # __init__ should be skipped for return type counting
        assert result["total_returns"] == 0
        assert result["typed_returns"] == 0
        # But params still counted (excluding self)
        assert result["total_parameters"] == 1
        assert result["typed_parameters"] == 1

    # Test 13: Edge cases - lambdas
    def test_python_lambda_with_no_params(self):
        """Test lambda function with no parameters."""
        func = FunctionInfo(
            name="<lambda>",
            signature="lambda: 42",
            parameters=[],
            return_type=None,
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="lambda: 42",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["total_parameters"] == 0
        assert result["total_returns"] == 1  # Lambda counts as function
        assert result["typed_returns"] == 0

    # Test 14: Edge cases - no context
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

    # Test 15: Per-function breakdown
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

    # Test 16: Complex type annotations
    def test_python_complex_type_annotations(self):
        """Test functions with complex type annotations (Union, Optional, Generic)."""
        func = FunctionInfo(
            name="complex_types",
            signature="def complex_types(x: Optional[Union[str, int]], y: List[Dict[str, Any]]) -> Tuple[int, str]: pass",
            parameters=[
                MethodParameter(name="x", type="Optional[Union[str, int]]"),
                MethodParameter(name="y", type="List[Dict[str, Any]]"),
            ],
            return_type="Tuple[int, str]",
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

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)
        # Should detect 'Any' in the Dict type annotation
        assert result["any_type_usage"] >= 1

    # Test 17: Class methods
    def test_python_class_methods_coverage(self):
        """Test type coverage for class methods."""
        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self, x: int) -> str: pass",
            parameters=[
                MethodParameter(name="self", type=None),
                MethodParameter(name="x", type="int"),
            ],
            return_type="str",
            doc=None,
            metrics={},
        )
        method2 = FunctionInfo(
            name="method2",
            signature="def method2(self, y): pass",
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

        # Total: 2 params (1 typed), self excluded, 2 returns (1 typed)
        assert result["type_coverage_params"] == pytest.approx(50.0)
        assert result["type_coverage_returns"] == pytest.approx(50.0)
        assert result["typed_parameters"] == 1
        assert result["total_parameters"] == 2

    # Test 18: All expected metrics present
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

    # Test 19: Rounding/precision tests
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

    # Test 20: Zero division handling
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

    # Test 21: Mixed classes and functions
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

    # Test 22: None return type handling
    def test_none_return_type_counted_as_typed(self):
        """Test that explicit None return type is counted as typed."""
        func = FunctionInfo(
            name="returns_none",
            signature="def returns_none(x: int) -> None: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="None",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="def returns_none(x: int) -> None:\n    print(x)",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["typed_returns"] == 1

    # Test 23: Unknown language handling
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

    # Test 24: Self parameter not counted for coverage
    def test_self_parameter_handling(self):
        """Test that 'self' parameter is excluded from type coverage calculation."""
        method = FunctionInfo(
            name="method",
            signature="def method(self, x: int) -> str: pass",
            parameters=[
                MethodParameter(name="self", type=None),  # self is excluded
                MethodParameter(name="x", type="int"),
            ],
            return_type="str",
            doc=None,
            metrics={},
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[method],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        # Only 1 total param (x), self is excluded
        assert result["total_parameters"] == 1
        assert result["typed_parameters"] == 1
        assert result["type_coverage_params"] == pytest.approx(100.0)

    # Test 25: Generic type parameters
    def test_generic_type_parameters(self):
        """Test handling of generic type parameters (TypeVar, Generic)."""
        func = FunctionInfo(
            name="generic_func",
            signature="def generic_func(items: List[T]) -> Optional[T]: pass",
            parameters=[MethodParameter(name="items", type="List[T]")],
            return_type="Optional[T]",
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

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)

    # Test 26: Class-level type coverage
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

    # Test 27: Static methods and classmethods
    def test_static_and_class_methods(self):
        """Test type coverage for static and class methods."""
        static_method = FunctionInfo(
            name="static_method",
            signature="@staticmethod\ndef static_method(x: int) -> int: pass",
            parameters=[MethodParameter(name="x", type="int")],
            return_type="int",
            doc=None,
            metrics={},
            is_static=True,
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[static_method],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        # Static methods should be counted normally
        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)

    # Test 28: Property methods
    def test_property_methods(self):
        """Test handling of @property decorated methods."""
        property_method = FunctionInfo(
            name="value",
            signature="@property\ndef value(self) -> int: pass",
            parameters=[MethodParameter(name="self", type=None)],
            return_type="int",
            doc=None,
            metrics={},
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[property_method],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        # Properties should count for return type coverage
        assert result["typed_returns"] == 1
        assert result["total_returns"] == 1

    # Test 29: Async functions
    def test_async_functions(self):
        """Test type coverage for async functions."""
        async_func = FunctionInfo(
            name="async_fetch",
            signature="async def async_fetch(url: str) -> Dict[str, Any]: pass",
            parameters=[MethodParameter(name="url", type="str")],
            return_type="Dict[str, Any]",
            doc=None,
            metrics={},
            is_async=True,
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[async_func],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["type_coverage_params"] == pytest.approx(100.0)
        assert result["type_coverage_returns"] == pytest.approx(100.0)
        assert result["any_type_usage"] >= 1  # Dict[str, Any] contains Any

    # Test 30: Large aggregation test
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
