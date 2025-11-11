"""
Tests for CyclomaticComplexityExtractor.

This module tests the cyclomatic complexity calculation,
focusing on edge cases and aggregation logic.
"""

import pytest

from code_analysis.metrics.extractors.cyclomatic import CyclomaticComplexityExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class TestCyclomaticComplexityExtractor:
    """Test suite for CyclomaticComplexityExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = CyclomaticComplexityExtractor()

    def test_extract_empty_code(self):
        """Test extraction with no functions or classes."""
        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 0
        assert result["avg_cyclomatic_complexity"] == 0.0
        assert result["cyclomatic_complexity_per_class"] == {}
        assert result["cyclomatic_complexity_per_method"] == {}

    def test_extract_function_without_metrics(self):
        """Test extraction with functions that have no metrics."""
        func = FunctionInfo(
            name="test_func",
            signature="def test_func(): pass",
            doc=None,
            metrics=None,  # No metrics
            parameters=[],
        )

        result = self.extractor.extract(
            code="def test_func(): pass",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,
        )

        # Should fall back to base complexity of 1
        assert result["max_cyclomatic_complexity"] == 1
        assert result["avg_cyclomatic_complexity"] == 1.0
        assert result["cyclomatic_complexity_per_method"]["test_func"] == 1

    def test_extract_function_with_metrics(self):
        """Test extraction with functions that have pre-calculated metrics."""
        func = FunctionInfo(
            name="complex_func",
            signature="def complex_func(): ...",
            doc=None,
            metrics={"cyclomatic_complexity": 5},
            parameters=[],
        )

        result = self.extractor.extract(
            code="def complex_func(): ...",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 5
        assert result["avg_cyclomatic_complexity"] == 5.0
        assert result["cyclomatic_complexity_per_method"]["complex_func"] == 5

    def test_extract_mixed_functions(self):
        """Test extraction with mix of functions with/without metrics."""
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 3},
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): pass",
            doc=None,
            metrics=None,  # No metrics
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 3
        assert result["avg_cyclomatic_complexity"] == 2.0  # (3 + 1) / 2
        assert result["cyclomatic_complexity_per_method"]["func1"] == 3
        assert result["cyclomatic_complexity_per_method"]["func2"] == 1

    def test_extract_class_with_methods(self):
        """Test extraction with class methods."""
        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 4},
            parameters=[],
        )
        method2 = FunctionInfo(
            name="method2",
            signature="def method2(self): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 6},
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method1, method2],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 6
        assert result["avg_cyclomatic_complexity"] == 5.0  # (4 + 6) / 2
        assert result["cyclomatic_complexity_per_class"]["TestClass"] == 10  # 4 + 6
        assert result["cyclomatic_complexity_per_method"]["TestClass.method1"] == 4
        assert result["cyclomatic_complexity_per_method"]["TestClass.method2"] == 6

    def test_extract_multiple_classes(self):
        """Test extraction with multiple classes."""
        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 2},
            parameters=[],
        )
        method2 = FunctionInfo(
            name="method2",
            signature="def method2(self): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 3},
            parameters=[],
        )

        cls1 = ClassInfo(name="Class1", doc=None, methods=[method1], fields=None, bases=None)
        cls2 = ClassInfo(name="Class2", doc=None, methods=[method2], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 3
        assert result["avg_cyclomatic_complexity"] == 2.5  # (2 + 3) / 2
        assert result["cyclomatic_complexity_per_class"]["Class1"] == 2
        assert result["cyclomatic_complexity_per_class"]["Class2"] == 3

    def test_extract_class_with_no_methods(self):
        """Test extraction with class that has no methods."""
        cls = ClassInfo(
            name="EmptyClass",
            doc=None,
            methods=[],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 0
        assert result["avg_cyclomatic_complexity"] == 0.0
        assert result["cyclomatic_complexity_per_class"]["EmptyClass"] == 0
        assert result["cyclomatic_complexity_per_method"] == {}

    def test_extract_mixed_classes_and_functions(self):
        """Test extraction with both classes and standalone functions."""
        method = FunctionInfo(
            name="method",
            signature="def method(self): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 5},
            parameters=[],
        )
        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        func = FunctionInfo(
            name="standalone_func",
            signature="def standalone_func(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 3},
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func],
            ast_root=None,
            context=None,
        )

        assert result["max_cyclomatic_complexity"] == 5
        assert result["avg_cyclomatic_complexity"] == 4.0  # (5 + 3) / 2
        assert result["cyclomatic_complexity_per_class"]["MyClass"] == 5
        assert result["cyclomatic_complexity_per_method"]["MyClass.method"] == 5
        assert result["cyclomatic_complexity_per_method"]["standalone_func"] == 3

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "cyclomatic_complexity"
        assert self.extractor.depends_on == []

    def test_count_decision_points_if_statements(self):
        """Test counting decision points with if statements."""
        code = """
        if x > 0:
            pass
        elif x < 0:
            pass
        else:
            pass
        """
        count = self.extractor._count_decision_points_in_code(code)
        assert count == 3  # if, elif, else

    def test_count_decision_points_loops(self):
        """Test counting decision points with loops."""
        code = """
        for i in range(10):
            pass
        while x > 0:
            pass
        """
        count = self.extractor._count_decision_points_in_code(code)
        assert count == 2  # for, while

    def test_count_decision_points_boolean_operators(self):
        """Test counting decision points with boolean operators."""
        code = "if x > 0 && y < 10 || z == 5"
        count = self.extractor._count_decision_points_in_code(code)
        # 1 (if) + 1 (&&) + 1 (||) = 3
        assert count == 3

    def test_count_decision_points_ternary(self):
        """Test counting decision points with ternary operators."""
        code = "result = x > 0 ? 1 : 0"
        count = self.extractor._count_decision_points_in_code(code)
        assert count == 1  # ? operator

    def test_count_decision_points_exception_handling(self):
        """Test counting decision points with exception handling."""
        code = """
        try:
            pass
        except ValueError:
            pass
        catch Exception:
            pass
        """
        count = self.extractor._count_decision_points_in_code(code)
        assert count == 2  # except, catch

    def test_count_decision_points_case_statements(self):
        """Test counting decision points with case statements."""
        code = """
        switch x:
            case 1:
                pass
            case 2:
                pass
            case 3:
                pass
        """
        count = self.extractor._count_decision_points_in_code(code)
        assert count == 3  # 3 case statements

    def test_function_complexity_with_empty_metrics(self):
        """Test _get_function_complexity with empty metrics dict."""
        func = FunctionInfo(
            name="func",
            signature="def func(): pass",
            doc=None,
            metrics={},  # Empty dict, no cyclomatic_complexity key
            parameters=[],
        )

        complexity = self.extractor._get_function_complexity(func)
        assert complexity == 1  # Falls back to base complexity

    def test_function_complexity_with_non_int_value(self):
        """Test _get_function_complexity with non-integer complexity value."""
        func = FunctionInfo(
            name="func",
            signature="def func(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 5.7},  # Float value
            parameters=[],
        )

        complexity = self.extractor._get_function_complexity(func)
        assert complexity == 5  # Should convert to int
        assert isinstance(complexity, int)

    def test_averaging_rounds_correctly(self):
        """Test that average complexity is rounded to 2 decimal places."""
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 5},
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 4},
            parameters=[],
        )
        func3 = FunctionInfo(
            name="func3",
            signature="def func3(): pass",
            doc=None,
            metrics={"cyclomatic_complexity": 3},
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3],
            ast_root=None,
            context=None,
        )

        # (5 + 4 + 3) / 3 = 4.0
        assert result["avg_cyclomatic_complexity"] == 4.0
        assert isinstance(result["avg_cyclomatic_complexity"], float)
