"""
Tests for RFCExtractor.

This module tests Response For Class (RFC) calculation, which measures
the number of methods that can execute in response to a message.
"""

from unittest.mock import Mock

import pytest

from code_analysis.metrics.extractors.rfc import RFCExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class TestRFCExtractor:
    """Test suite for RFCExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = RFCExtractor()

    def _create_mock_node(self, node_type: str, children: list = None, text: str = None):
        """Helper to create mock AST nodes."""
        node = Mock()
        node.type = node_type
        node.children = children if children is not None else []
        if text:
            node.text = text
        return node

    def test_extract_empty_code(self):
        """Test extraction with no classes."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_rfc"] == 0
        assert result["avg_rfc"] == 0.0
        assert result["rfc_per_class"] == {}

    def test_extract_class_with_no_methods(self):
        """Test class with no methods."""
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

        # RFC = 0 methods + 0 calls = 0
        assert result["rfc_per_class"]["EmptyClass"] == 0
        assert result["max_rfc"] == 0
        assert result["avg_rfc"] == 0.0

    def test_extract_class_with_only_methods_no_ast(self):
        """Test class with methods but no AST (estimation mode)."""
        method1 = FunctionInfo(
            name="method1",
            signature="void method1()",
            doc=None,
            metrics=None,
            parameters=[],
        )
        method2 = FunctionInfo(
            name="method2",
            signature="void method2()",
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

        # Without AST, estimation: 2 methods + (2 methods * 2 calls/method) = 6
        assert result["rfc_per_class"]["TestClass"] == 6
        assert result["max_rfc"] == 6

    def test_extract_with_ast_no_method_calls(self):
        """Test class with methods but no method calls (using AST)."""
        # Class node with no method calls
        method_body = self._create_mock_node("block", [
            self._create_mock_node("return_statement"),
        ])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="simpleMethod",
            signature="void simpleMethod()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # RFC = 1 method + 0 calls = 1
        assert result["rfc_per_class"]["TestClass"] == 1
        assert result["max_rfc"] == 1

    def test_extract_with_ast_simple_method_call(self):
        """Test class with a simple method call."""
        # Create a simple method call: foo()
        identifier = self._create_mock_node("identifier", text="foo")
        call_node = self._create_mock_node("call_expression", [identifier])

        method_body = self._create_mock_node("block", [call_node])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # RFC = 1 method + 1 call = 2
        assert result["rfc_per_class"]["TestClass"] == 2

    def test_extract_with_ast_multiple_method_calls(self):
        """Test class with multiple method calls."""
        # Create three different method calls
        call1 = self._create_mock_node("call_expression", [
            self._create_mock_node("identifier", text="foo")
        ])
        call2 = self._create_mock_node("call_expression", [
            self._create_mock_node("identifier", text="bar")
        ])
        call3 = self._create_mock_node("call_expression", [
            self._create_mock_node("identifier", text="baz")
        ])

        method_body = self._create_mock_node("block", [call1, call2, call3])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # RFC = 1 method + 3 calls = 4
        assert result["rfc_per_class"]["TestClass"] == 4

    def test_extract_with_ast_duplicate_method_calls(self):
        """Test that duplicate method calls are counted only once."""
        # Same method called twice
        call1 = self._create_mock_node("call_expression", [
            self._create_mock_node("identifier", text="foo")
        ])
        call2 = self._create_mock_node("call_expression", [
            self._create_mock_node("identifier", text="foo")
        ])

        method_body = self._create_mock_node("block", [call1, call2])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # RFC = 1 method + 1 unique call = 2 (not 3)
        assert result["rfc_per_class"]["TestClass"] == 2

    def test_extract_with_member_access_call(self):
        """Test method call with member access (obj.method())."""
        # Create member access: obj.foo()
        identifier = self._create_mock_node("identifier", text="foo")
        member_access = self._create_mock_node("member_access_expression", [identifier])
        call_node = self._create_mock_node("call_expression", [member_access])

        method_body = self._create_mock_node("block", [call_node])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # RFC = 1 method + 1 call (foo) = 2
        assert result["rfc_per_class"]["TestClass"] == 2

    def test_extract_multiple_classes(self):
        """Test extraction with multiple classes."""
        method1 = FunctionInfo(name="m1", signature="void m1()", doc=None, metrics=None, parameters=[])
        cls1 = ClassInfo(name="Class1", doc=None, methods=[method1], fields=None, bases=None)

        method2a = FunctionInfo(name="m2a", signature="void m2a()", doc=None, metrics=None, parameters=[])
        method2b = FunctionInfo(name="m2b", signature="void m2b()", doc=None, metrics=None, parameters=[])
        method2c = FunctionInfo(name="m2c", signature="void m2c()", doc=None, metrics=None, parameters=[])
        cls2 = ClassInfo(name="Class2", doc=None, methods=[method2a, method2b, method2c], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Class1: 1 method + 2 calls (small class) = 3
        # Class2: 3 methods + 9 calls (medium class, 3 per method) = 12
        assert result["rfc_per_class"]["Class1"] == 3
        assert result["rfc_per_class"]["Class2"] == 12
        assert result["max_rfc"] == 12
        # Average: (3 + 12) / 2 = 7.5
        assert result["avg_rfc"] == 7.5

    def test_extract_different_call_node_types(self):
        """Test recognition of different method call node types."""
        # Test various call node type names
        call_types = [
            "call_expression",
            "method_invocation",
            "invocation_expression",
            "call",
            "method_call",
        ]

        for call_type in call_types:
            call_node = self._create_mock_node(call_type, [
                self._create_mock_node("identifier", text="testMethod")
            ])

            method_body = self._create_mock_node("block", [call_node])
            method_node = self._create_mock_node("method_declaration", [method_body])
            class_name_identifier = self._create_mock_node("identifier", text="TestClass")
            class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
            ast_root = self._create_mock_node("program", [class_node])

            method = FunctionInfo(
                name="caller",
                signature="void caller()",
                doc=None,
                metrics=None,
                parameters=[],
            )

            cls = ClassInfo(
                name="TestClass",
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

            # Should recognize all call types
            assert result["rfc_per_class"]["TestClass"] == 2, f"Failed for {call_type}"

    def test_extract_estimation_small_class(self):
        """Test estimation for small class (1-2 methods)."""
        method = FunctionInfo(name="m1", signature="void m1()", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="SmallClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Small class: 1 method + (1 * 2 calls/method) = 3
        assert result["rfc_per_class"]["SmallClass"] == 3

    def test_extract_estimation_medium_class(self):
        """Test estimation for medium class (3-5 methods)."""
        methods = [
            FunctionInfo(name=f"m{i}", signature=f"void m{i}()", doc=None, metrics=None, parameters=[])
            for i in range(4)
        ]
        cls = ClassInfo(name="MediumClass", doc=None, methods=methods, fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Medium class: 4 methods + (4 * 3 calls/method) = 16
        assert result["rfc_per_class"]["MediumClass"] == 16

    def test_extract_estimation_large_class(self):
        """Test estimation for large class (6+ methods)."""
        methods = [
            FunctionInfo(name=f"m{i}", signature=f"void m{i}()", doc=None, metrics=None, parameters=[])
            for i in range(8)
        ]
        cls = ClassInfo(name="LargeClass", doc=None, methods=methods, fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Large class: 8 methods + (8 * 4 calls/method) = 40
        assert result["rfc_per_class"]["LargeClass"] == 40

    def test_extract_handles_bytes_text(self):
        """Test handling of bytes text in AST nodes."""
        identifier = self._create_mock_node("identifier", text=b"foo")  # bytes instead of str
        call_node = self._create_mock_node("call_expression", [identifier])

        method_body = self._create_mock_node("block", [call_node])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # Should handle bytes text correctly
        assert result["rfc_per_class"]["TestClass"] == 2

    def test_extract_handles_no_identifier_in_call(self):
        """Test handling of call nodes without identifiers."""
        # Call node with no identifier child
        call_node = self._create_mock_node("call_expression", [
            self._create_mock_node("some_other_node")
        ])

        method_body = self._create_mock_node("block", [call_node])
        method_node = self._create_mock_node("method_declaration", [method_body])
        class_name_identifier = self._create_mock_node("identifier", text="TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_identifier, method_node])
        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="caller",
            signature="void caller()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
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

        # Should handle gracefully, counting only the method
        assert result["rfc_per_class"]["TestClass"] == 1

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "rfc"
        assert self.extractor.depends_on == []

    def test_extract_very_high_rfc(self):
        """Test with a class having very high RFC."""
        # Create a class with 20 methods
        methods = [
            FunctionInfo(name=f"m{i}", signature=f"void m{i}()", doc=None, metrics=None, parameters=[])
            for i in range(20)
        ]
        cls = ClassInfo(name="ComplexClass", doc=None, methods=methods, fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Large class: 20 methods + (20 * 4 calls/method) = 100
        assert result["rfc_per_class"]["ComplexClass"] == 100
        assert result["max_rfc"] == 100

    def test_extract_averaging_rounds_correctly(self):
        """Test that average RFC is rounded to 2 decimal places."""
        # Create classes with specific RFCs to test rounding
        cls1 = ClassInfo(name="C1", doc=None, methods=[
            FunctionInfo(name="m1", signature="void m1()", doc=None, metrics=None, parameters=[])
        ], fields=None, bases=None)

        cls2 = ClassInfo(name="C2", doc=None, methods=[
            FunctionInfo(name="m1", signature="void m1()", doc=None, metrics=None, parameters=[]),
            FunctionInfo(name="m2", signature="void m2()", doc=None, metrics=None, parameters=[]),
        ], fields=None, bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=None,
            context=None,
        )

        # C1: 1 method + 2 calls = 3
        # C2: 2 methods + 4 calls = 6
        # Average: (3 + 6) / 2 = 4.5
        assert result["avg_rfc"] == 4.5
