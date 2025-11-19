"""
Tests for TypeSafetyExtractor - Python.

This module tests Python type safety coverage calculation through type hints.

Tests cover:
- Parameter type hint coverage
- Return type hint coverage
- Overall type coverage calculation
- 'Any' type usage detection
- Complex type annotations (Union, Optional, Generic)
- Special parameter handling (self, cls)
- Async functions
- Properties and decorators
"""

import pytest

from code_analysis.models import (
    ClassInfo,
    FunctionInfo,
    MethodParameter,
)
from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyPython:
    """Test suite for TypeSafetyExtractor - Python type hints."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    # ========================================================================
    # Python Type Coverage - Fully Typed
    # ========================================================================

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

    # ========================================================================
    # Python Type Coverage - Partially Typed
    # ========================================================================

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

    # ========================================================================
    # Python Type Coverage - Untyped
    # ========================================================================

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

    # ========================================================================
    # Python Any Usage Detection
    # ========================================================================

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

    # ========================================================================
    # Complex Type Annotations
    # ========================================================================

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

    # ========================================================================
    # Special Parameters (self, cls)
    # ========================================================================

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

    # ========================================================================
    # Async Functions
    # ========================================================================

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

    # ========================================================================
    # None Return Type
    # ========================================================================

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

    # ========================================================================
    # Class Methods
    # ========================================================================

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

    # ========================================================================
    # Lambda Functions
    # ========================================================================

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
