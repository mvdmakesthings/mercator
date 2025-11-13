"""
Tests for DocumentationExtractor.

This module tests documentation coverage and completeness calculation,
which analyzes whether code elements have documentation and whether
that documentation is complete with parameters, returns, and exceptions.
"""

import pytest

from code_analysis.metrics.extractors.documentation import DocumentationExtractor
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FunctionInfo,
    MethodParameter,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)


class TestDocumentationExtractor:
    """Test suite for DocumentationExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DocumentationExtractor()

    # Test 1: Basic coverage calculation
    def test_extract_basic_coverage_functions(self):
        """Test basic coverage with 3 functions: 2 documented, 1 not → 66.67% coverage."""
        func1 = FunctionInfo(
            name="documented_func1",
            signature="def documented_func1(): pass",
            doc=Documentation(summary="This is documented"),
            metrics=None,
            parameters=[],
        )
        func2 = FunctionInfo(
            name="documented_func2",
            signature="def documented_func2(): pass",
            doc=Documentation(summary="This is also documented"),
            metrics=None,
            parameters=[],
        )
        func3 = FunctionInfo(
            name="undocumented_func",
            signature="def undocumented_func(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 66.67
        assert result["documented_items"] == 2
        assert result["undocumented_items"] == 1
        assert result["total_items"] == 3

    def test_extract_basic_coverage_classes(self):
        """Test basic coverage with 2 classes: 1 documented, 1 not → 50% coverage."""
        cls1 = ClassInfo(
            name="DocumentedClass",
            doc=Documentation(summary="This class is documented"),
            methods=[],
        )
        cls2 = ClassInfo(
            name="UndocumentedClass",
            doc=None,
            methods=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 50.0
        assert result["documented_items"] == 1
        assert result["undocumented_items"] == 1
        assert result["total_items"] == 2

    def test_extract_mixed_classes_and_functions(self):
        """Test coverage with mixed classes and functions."""
        # 1 documented class
        cls = ClassInfo(
            name="MyClass",
            doc=Documentation(summary="Class documentation"),
            methods=[
                FunctionInfo(
                    name="method1",
                    signature="def method1(self): pass",
                    doc=Documentation(summary="Method doc"),
                    metrics=None,
                    parameters=[],
                )
            ],
        )

        # 1 undocumented function
        func = FunctionInfo(
            name="my_func",
            signature="def my_func(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )

        # Total: 3 items (class, method, function)
        # Documented: 2 (class, method)
        # Coverage: 66.67%

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 66.67
        assert result["documented_items"] == 2
        assert result["undocumented_items"] == 1
        assert result["total_items"] == 3

    # Test 2: Completeness calculation
    def test_extract_completeness_with_structured_doc_complete(self):
        """Test completeness with function having complete StructuredDocumentation → 100%."""
        func = FunctionInfo(
            name="complete_func",
            signature="def complete_func(x: int) -> str: pass",
            doc=StructuredDocumentation(
                summary="Complete documentation",
                parameters={
                    "x": ParameterDoc(name="x", type="int", description="Parameter x")
                },
                returns=ReturnDoc(type="str", description="Returns string"),
            ),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 100.0

    def test_extract_completeness_missing_params(self):
        """Test completeness with StructuredDocumentation missing param docs → incomplete."""
        func = FunctionInfo(
            name="incomplete_func",
            signature="def incomplete_func(x: int) -> str: pass",
            doc=StructuredDocumentation(
                summary="Incomplete documentation",
                # Missing parameters
                returns=ReturnDoc(type="str", description="Returns string"),
            ),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 0.0

    def test_extract_completeness_missing_return(self):
        """Test completeness with StructuredDocumentation missing return docs → incomplete."""
        func = FunctionInfo(
            name="incomplete_func",
            signature="def incomplete_func(x: int) -> str: pass",
            doc=StructuredDocumentation(
                summary="Incomplete documentation",
                parameters={
                    "x": ParameterDoc(name="x", type="int", description="Parameter x")
                },
                # Missing returns
            ),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 0.0

    def test_extract_completeness_simple_documentation(self):
        """Test completeness with simple Documentation (not structured) → incomplete."""
        func = FunctionInfo(
            name="simple_doc_func",
            signature="def simple_doc_func(x: int) -> str: pass",
            doc=Documentation(summary="Simple documentation"),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 0.0

    def test_extract_completeness_class_with_structured_doc(self):
        """Test completeness with class having StructuredDocumentation → complete."""
        cls = ClassInfo(
            name="CompleteClass",
            doc=StructuredDocumentation(
                summary="Complete class documentation",
                details="Additional details",
            ),
            methods=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 100.0

    # Test 3: Undocumented public items count
    def test_extract_undocumented_public_items(self):
        """Test counting undocumented public items."""
        func1 = FunctionInfo(
            name="public_func",
            signature="def public_func(): pass",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )
        func2 = FunctionInfo(
            name="private_func",
            signature="def _private_func(): pass",
            doc=None,
            metrics=None,
            access="private",
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"total_lines": 100},
        )

        # Only public function should be counted
        assert result["undocumented_public_items"] == 1
        assert result["undocumented_items"] == 2

    def test_extract_undocumented_public_class_methods(self):
        """Test counting undocumented public class methods."""
        cls = ClassInfo(
            name="MyClass",
            doc=Documentation(summary="Class doc"),
            methods=[
                FunctionInfo(
                    name="public_method",
                    signature="def public_method(self): pass",
                    doc=None,
                    metrics=None,
                    access="public",
                    parameters=[],
                ),
                FunctionInfo(
                    name="_private_method",
                    signature="def _private_method(self): pass",
                    doc=None,
                    metrics=None,
                    access="private",
                    parameters=[],
                ),
            ],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"total_lines": 100},
        )

        # Only public method should be counted
        assert result["undocumented_public_items"] == 1

    # Test 4: Edge cases
    def test_extract_empty_file(self):
        """Test with no classes/functions → 100% coverage (0/0 handled)."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context={"total_lines": 0},
        )

        assert result["documentation_coverage"] == 0.0
        assert result["documentation_completeness"] == 0.0
        assert result["total_items"] == 0
        assert result["documented_items"] == 0
        assert result["undocumented_items"] == 0
        assert result["undocumented_public_items"] == 0

    def test_extract_all_documented(self):
        """Test with all items documented → 100% coverage."""
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): pass",
            doc=Documentation(summary="Doc 1"),
            metrics=None,
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): pass",
            doc=Documentation(summary="Doc 2"),
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["undocumented_items"] == 0
        assert result["undocumented_public_items"] == 0

    def test_extract_none_documented(self):
        """Test with no items documented → 0% coverage."""
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 0.0
        assert result["documentation_completeness"] == 0.0
        assert result["documented_items"] == 0
        assert result["undocumented_items"] == 2

    def test_extract_with_none_values_for_doc_fields(self):
        """Test handling of None values for documentation fields."""
        func = FunctionInfo(
            name="func",
            signature="def func(): pass",
            doc=None,
            metrics=None,
            parameters=None,
            return_type=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 0.0
        assert result["undocumented_items"] == 1

    # Test 5: Aggregation scenarios
    def test_extract_multiple_files_scenario(self):
        """Test scenario simulating multiple files with different coverage."""
        # File 1: 80% coverage
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): pass",
            doc=Documentation(summary="Documented"),
            metrics=None,
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )

        result1 = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"total_lines": 50},
        )

        # File 2: 100% coverage
        func3 = FunctionInfo(
            name="func3",
            signature="def func3(): pass",
            doc=Documentation(summary="Documented"),
            metrics=None,
            parameters=[],
        )

        result2 = self.extractor.extract(
            code="",
            classes=[],
            functions=[func3],
            ast_root=None,
            context={"total_lines": 50},
        )

        # Verify individual file results
        assert result1["documentation_coverage"] == 50.0
        assert result2["documentation_coverage"] == 100.0

        # Simulate aggregation (would be done by MetricsAggregator)
        avg_coverage = (result1["documentation_coverage"] + result2["documentation_coverage"]) / 2
        assert avg_coverage == 75.0

    def test_extract_completeness_aggregation(self):
        """Test completeness aggregation across multiple files."""
        # File 1: 50% completeness
        func1 = FunctionInfo(
            name="complete_func",
            signature="def complete_func(x: int) -> str: pass",
            doc=StructuredDocumentation(
                summary="Complete",
                parameters={"x": ParameterDoc(name="x", type="int", description="X")},
                returns=ReturnDoc(type="str", description="Result"),
            ),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )
        func2 = FunctionInfo(
            name="incomplete_func",
            signature="def incomplete_func(x: int) -> str: pass",
            doc=Documentation(summary="Simple doc"),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="str",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_completeness"] == 50.0

    def test_extract_sum_undocumented_items_across_files(self):
        """Test summing undocumented items across files."""
        # File 1: 2 undocumented
        result1 = self.extractor.extract(
            code="",
            classes=[],
            functions=[
                FunctionInfo(name="f1", signature="def f1(): pass", doc=None, metrics=None, parameters=[]),
                FunctionInfo(name="f2", signature="def f2(): pass", doc=None, metrics=None, parameters=[]),
            ],
            ast_root=None,
            context={"total_lines": 50},
        )

        # File 2: 1 undocumented
        result2 = self.extractor.extract(
            code="",
            classes=[],
            functions=[
                FunctionInfo(name="f3", signature="def f3(): pass", doc=None, metrics=None, parameters=[]),
            ],
            ast_root=None,
            context={"total_lines": 50},
        )

        # Total undocumented: 3
        total_undocumented = result1["undocumented_public_items"] + result2["undocumented_public_items"]
        assert total_undocumented == 3

    # Test 6: Dependencies
    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "documentation"
        assert self.extractor.depends_on == ["loc"]

    def test_extract_with_loc_context(self):
        """Test that extractor can receive LOC data from context."""
        func = FunctionInfo(
            name="func",
            signature="def func(): pass",
            doc=Documentation(summary="Documented"),
            metrics=None,
            parameters=[],
        )

        context = {
            "total_lines": 100,
            "sloc": 80,
            "comment_lines": 20,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context=context,
        )

        # Should work regardless of context (context is optional)
        assert result["documentation_coverage"] == 100.0

    def test_extract_without_context(self):
        """Test that extractor works without context."""
        func = FunctionInfo(
            name="func",
            signature="def func(): pass",
            doc=Documentation(summary="Documented"),
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,
        )

        # Should work without context
        assert result["documentation_coverage"] == 100.0

    # Additional edge cases
    def test_extract_function_with_no_params_but_return(self):
        """Test function with no parameters but has return type."""
        func = FunctionInfo(
            name="get_value",
            signature="def get_value() -> int: pass",
            doc=StructuredDocumentation(
                summary="Get a value",
                returns=ReturnDoc(type="int", description="The value"),
            ),
            metrics=None,
            parameters=[],
            return_type="int",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 100.0

    def test_extract_function_with_void_return(self):
        """Test function with void/None return type doesn't require return doc."""
        func = FunctionInfo(
            name="do_something",
            signature="def do_something(x: int) -> None: pass",
            doc=StructuredDocumentation(
                summary="Do something",
                parameters={"x": ParameterDoc(name="x", type="int", description="Input")},
                # No returns field, but that's OK for None return
            ),
            metrics=None,
            parameters=[MethodParameter(name="x", type="int")],
            return_type="None",
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["documentation_completeness"] == 100.0

    def test_extract_class_with_no_methods(self):
        """Test class with no methods."""
        cls = ClassInfo(
            name="EmptyClass",
            doc=Documentation(summary="Empty class"),
            methods=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context={"total_lines": 100},
        )

        assert result["documentation_coverage"] == 100.0
        assert result["total_items"] == 1

    def test_extract_internal_access_not_counted_as_public(self):
        """Test that internal access items are not counted as undocumented public."""
        func = FunctionInfo(
            name="internal_func",
            signature="def internal_func(): pass",
            doc=None,
            metrics=None,
            access="internal",
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"total_lines": 100},
        )

        # Internal should not be counted as undocumented public
        assert result["undocumented_public_items"] == 0
        assert result["undocumented_items"] == 1
