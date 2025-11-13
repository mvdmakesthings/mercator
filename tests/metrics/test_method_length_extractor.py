"""
Tests for MethodLengthExtractor.

This module tests method length calculation, focusing on
accurate line counting from AST nodes and proper aggregation.
"""

from unittest.mock import Mock

import pytest

from code_analysis.metrics.extractors.method_length import MethodLengthExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class TestMethodLengthExtractor:
    """Test suite for MethodLengthExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = MethodLengthExtractor()

    def _create_mock_method_node(self, node_type, method_name, start_line, end_line, identifier_type="identifier"):
        """Helper to create properly structured mock method nodes."""
        identifier = Mock()
        identifier.type = identifier_type
        identifier.text = method_name.encode() if isinstance(method_name, str) else method_name
        identifier.children = []

        method_node = Mock()
        method_node.type = node_type
        method_node.start_point = (start_line, 0)
        method_node.end_point = (end_line, 0)
        method_node.children = [identifier]

        return method_node

    def test_extract_empty_code(self):
        """Test extraction with no functions or classes."""
        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_method_length"] == 0
        assert result["min_method_length"] == 0
        assert result["avg_method_length"] == 0.0
        assert result["method_length_per_class"] == {}

    def test_extract_without_ast_single_function(self):
        """Test estimation when AST is not available for standalone function."""
        func = FunctionInfo(
            name="test_func",
            signature="def test_func(): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="def test_func(): pass",
            classes=[],
            functions=[func],
            ast_root=None,  # No AST
            context=None,
        )

        # Should use estimation
        assert result["max_method_length"] == 20  # Estimated max
        assert result["min_method_length"] == 5  # Estimated min
        assert result["avg_method_length"] == 10.0  # Estimated avg
        assert result["method_length_per_class"] == {}

    def test_extract_without_ast_class_methods(self):
        """Test estimation when AST is not available for class methods."""
        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self): pass",
            doc=None,
            metrics=None,
            parameters=[],
        )
        method2 = FunctionInfo(
            name="method2",
            signature="def method2(self): pass",
            doc=None,
            metrics=None,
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

        # Should estimate: 2 methods * 10 lines each = 20 total
        assert result["method_length_per_class"]["TestClass"] == 20

    def test_extract_with_ast_single_method(self):
        """Test extraction with AST for a single method."""
        method_node = self._create_mock_method_node("method_declaration", "myMethod", 10, 25)

        ast_root = Mock()
        ast_root.children = [method_node]

        method = FunctionInfo(
            name="myMethod",
            signature="public void myMethod() {...}",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # Line 10 to 25 inclusive = 16 lines
        assert result["max_method_length"] == 16
        assert result["min_method_length"] == 16
        assert result["avg_method_length"] == 16.0
        assert result["method_length_per_class"]["MyClass"] == 16

    def test_extract_with_ast_multiple_methods(self):
        """Test extraction with AST for multiple methods."""
        method1_node = self._create_mock_method_node("method_declaration", "method1", 5, 14)
        method2_node = self._create_mock_method_node("method_declaration", "method2", 16, 35)

        ast_root = Mock()
        ast_root.children = [method1_node, method2_node]

        method1 = FunctionInfo(name="method1", signature="def method1(): ...", doc=None, metrics=None, parameters=[])
        method2 = FunctionInfo(name="method2", signature="def method2(): ...", doc=None, metrics=None, parameters=[])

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
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 20
        assert result["min_method_length"] == 10
        assert result["avg_method_length"] == 15.0  # (10 + 20) / 2
        assert result["method_length_per_class"]["TestClass"] == 30  # 10 + 20

    def test_extract_with_ast_multiple_classes(self):
        """Test extraction with multiple classes."""
        method1_node = self._create_mock_method_node("method_declaration", "method1", 5, 12)
        method2_node = self._create_mock_method_node("method_declaration", "method2", 20, 31)

        ast_root = Mock()
        ast_root.children = [method1_node, method2_node]

        method1 = FunctionInfo(name="method1", signature="def method1(): ...", doc=None, metrics=None, parameters=[])
        method2 = FunctionInfo(name="method2", signature="def method2(): ...", doc=None, metrics=None, parameters=[])

        cls1 = ClassInfo(name="Class1", doc=None, methods=[method1], fields=None, bases=None)
        cls2 = ClassInfo(name="Class2", doc=None, methods=[method2], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 12
        assert result["min_method_length"] == 8
        assert result["avg_method_length"] == 10.0  # (8 + 12) / 2
        assert result["method_length_per_class"]["Class1"] == 8
        assert result["method_length_per_class"]["Class2"] == 12

    def test_extract_mixed_classes_and_standalone_functions(self):
        """Test extraction with both class methods and standalone functions."""
        method_node = self._create_mock_method_node("method_declaration", "classMethod", 10, 19)
        func_node = self._create_mock_method_node("function_definition", "standaloneFunc", 30, 39)

        ast_root = Mock()
        ast_root.children = [method_node, func_node]

        method = FunctionInfo(name="classMethod", signature="def classMethod(self): ...", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        func = FunctionInfo(name="standaloneFunc", signature="def standaloneFunc(): ...", doc=None, metrics=None, parameters=[])

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 10
        assert result["min_method_length"] == 10
        assert result["avg_method_length"] == 10.0
        assert result["method_length_per_class"]["MyClass"] == 10

    def test_extract_class_with_no_methods(self):
        """Test extraction with a class that has no methods."""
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

        assert result["max_method_length"] == 0
        assert result["min_method_length"] == 0
        assert result["avg_method_length"] == 0.0
        assert result["method_length_per_class"] == {}

    def test_extract_short_and_long_methods(self):
        """Test extraction with methods of varying lengths."""
        short_node = self._create_mock_method_node("method_declaration", "shortMethod", 5, 7)
        long_node = self._create_mock_method_node("method_declaration", "longMethod", 10, 109)

        ast_root = Mock()
        ast_root.children = [short_node, long_node]

        short_method = FunctionInfo(name="shortMethod", signature="def shortMethod(): ...", doc=None, metrics=None, parameters=[])
        long_method = FunctionInfo(name="longMethod", signature="def longMethod(): ...", doc=None, metrics=None, parameters=[])

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[short_method, long_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 100
        assert result["min_method_length"] == 3
        assert result["avg_method_length"] == 51.5  # (3 + 100) / 2
        assert result["method_length_per_class"]["MyClass"] == 103  # 3 + 100

    def test_extract_with_python_function_node_type(self):
        """Test extraction with Python function_definition node type."""
        func_node = self._create_mock_method_node("function_definition", "pythonFunc", 1, 5)

        ast_root = Mock()
        ast_root.children = [func_node]

        func = FunctionInfo(name="pythonFunc", signature="def pythonFunc(): ...", doc=None, metrics=None, parameters=[])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 5
        assert result["min_method_length"] == 5
        assert result["avg_method_length"] == 5.0

    def test_extract_with_javascript_arrow_function(self):
        """Test extraction with JavaScript arrow_function node type."""
        func_node = self._create_mock_method_node("arrow_function", "arrowFunc", 10, 12)

        ast_root = Mock()
        ast_root.children = [func_node]

        func = FunctionInfo(name="arrowFunc", signature="const arrowFunc = () => {...}", doc=None, metrics=None, parameters=[])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 3
        assert result["min_method_length"] == 3
        assert result["avg_method_length"] == 3.0

    def test_extract_with_nested_nodes(self):
        """Test that nested method nodes are found correctly."""
        method_node = self._create_mock_method_node("method_declaration", "nestedMethod", 5, 10)

        class_node = Mock()
        class_node.type = "class_declaration"
        class_node.children = [method_node]

        ast_root = Mock()
        ast_root.children = [class_node]

        method = FunctionInfo(name="nestedMethod", signature="def nestedMethod(): ...", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 6
        assert result["min_method_length"] == 6
        assert result["avg_method_length"] == 6.0
        assert result["method_length_per_class"]["MyClass"] == 6

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "method_length"
        assert self.extractor.depends_on == []

    def test_averaging_rounds_correctly(self):
        """Test that average length is rounded to 2 decimal places."""
        method1_node = self._create_mock_method_node("method_declaration", "method1", 1, 5)
        method2_node = self._create_mock_method_node("method_declaration", "method2", 10, 15)
        method3_node = self._create_mock_method_node("method_declaration", "method3", 20, 26)

        ast_root = Mock()
        ast_root.children = [method1_node, method2_node, method3_node]

        method1 = FunctionInfo(name="method1", signature="def method1(): ...", doc=None, metrics=None, parameters=[])
        method2 = FunctionInfo(name="method2", signature="def method2(): ...", doc=None, metrics=None, parameters=[])
        method3 = FunctionInfo(name="method3", signature="def method3(): ...", doc=None, metrics=None, parameters=[])

        cls = ClassInfo(name="TestClass", doc=None, methods=[method1, method2, method3], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # (5 + 6 + 7) / 3 = 6.0
        assert result["avg_method_length"] == 6.0
        assert isinstance(result["avg_method_length"], float)

    def test_method_name_extraction_with_name_node(self):
        """Test method name extraction when identifier is in 'name' node."""
        method_node = self._create_mock_method_node("method_declaration", "methodWithName", 1, 5, identifier_type="name")

        ast_root = Mock()
        ast_root.children = [method_node]

        method = FunctionInfo(name="methodWithName", signature="def methodWithName(): ...", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_method_length"] == 5
        assert "MyClass" in result["method_length_per_class"]

    def test_method_node_without_name(self):
        """Test handling of method nodes that don't have a name."""
        method_node = Mock()
        method_node.type = "method_declaration"
        method_node.start_point = (1, 0)
        method_node.end_point = (5, 0)
        method_node.children = []  # No identifier child

        ast_root = Mock()
        ast_root.children = [method_node]

        method = FunctionInfo(name="anonymousMethod", signature="def anonymousMethod(): ...", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # Should skip nodes without names
        assert result["max_method_length"] == 0
        assert result["method_length_per_class"] == {}
