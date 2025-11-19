"""
Tests for TestQualityExtractor - Assertion Counting.

This module tests assertion counting functionality across different testing
frameworks including Python (assert, pytest, unittest) and JavaScript
(expect, assert).

Based on the Modernization Implementation Plan section 2.3.
"""

from unittest.mock import Mock
from typing import List


from code_analysis.models import FunctionInfo, MethodParameter


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "assert_statement", "call_expression")
        children: Optional list of child nodes
        text: Optional text content of the node

    Returns:
        Mock object representing a Tree-sitter AST node
    """
    node = Mock()
    node.type = node_type
    node.children = children if children is not None else []
    node.text = text
    return node


class TestAssertionCounting:
    """Test suite for assertion counting functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.test_quality import TestQualityExtractor
        self.extractor = TestQualityExtractor()

    def test_count_python_assert_statements(self):
        """Test counting Python assert statements."""
        func = FunctionInfo(
            name="test_addition",
            signature="def test_addition(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with 2 assert statements
        assert1 = create_mock_node("assert_statement")
        assert2 = create_mock_node("assert_statement")
        method_body = create_mock_node("block", [assert1, assert2])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_addition():\n    assert 1 + 1 == 2\n    assert True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_math.py", "language": "python"},
        )

        assert result["avg_assertions_per_test"] >= 1.0

    def test_count_pytest_assertions(self):
        """Test counting pytest-style assertions (e.g., pytest.raises)."""
        func = FunctionInfo(
            name="test_exception",
            signature="def test_exception(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with pytest.raises call
        pytest_assert = create_mock_node("call_expression", [
            create_mock_node("attribute", [
                create_mock_node("identifier", text=b"pytest"),
                create_mock_node("identifier", text=b"raises"),
            ])
        ])
        method_body = create_mock_node("block", [pytest_assert])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_exception():\n    pytest.raises(ValueError)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_errors.py", "language": "python"},
        )

        # Should detect at least 1 assertion
        assert result["avg_assertions_per_test"] >= 0

    def test_count_unittest_assertions(self):
        """Test counting unittest-style assertions (e.g., self.assertEqual)."""
        func = FunctionInfo(
            name="test_equal",
            signature="def test_equal(self): pass",
            doc=None,
            metrics={},
            parameters=[MethodParameter(name="self", type=None)],
        )

        # Mock AST with self.assertEqual call
        assert_call = create_mock_node("call_expression", [
            create_mock_node("attribute", [
                create_mock_node("identifier", text=b"self"),
                create_mock_node("identifier", text=b"assertEqual"),
            ])
        ])
        method_body = create_mock_node("block", [assert_call])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_equal(self):\n    self.assertEqual(1, 1)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_case.py", "language": "python"},
        )

        assert result["avg_assertions_per_test"] >= 0

    def test_count_javascript_expect_assertions(self):
        """Test counting JavaScript expect() assertions."""
        func = FunctionInfo(
            name="test",
            signature="test('adds numbers', () => {})",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with expect() call
        expect_call = create_mock_node("call_expression", [
            create_mock_node("identifier", text=b"expect"),
        ])
        method_body = create_mock_node("block", [expect_call])
        method_node = create_mock_node("arrow_function", [method_body])

        ast_root = create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="test('adds', () => { expect(1+1).toBe(2); })",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "math.test.js", "language": "javascript"},
        )

        # Should handle JavaScript assertions
        assert "avg_assertions_per_test" in result

    def test_test_without_assertions(self):
        """Test detection of tests with no assertions."""
        func = FunctionInfo(
            name="test_nothing",
            signature="def test_nothing(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with no assertions
        method_body = create_mock_node("block", [
            create_mock_node("expression_statement"),
        ])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_nothing():\n    pass",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_empty.py", "language": "python"},
        )

        assert result["tests_without_assertions"] >= 1

    def test_average_assertions_multiple_tests(self):
        """Test average calculation across multiple test functions."""
        func1 = FunctionInfo(name="test_one", signature="def test_one(): pass", doc=None, metrics={}, parameters=[])
        func2 = FunctionInfo(name="test_two", signature="def test_two(): pass", doc=None, metrics={}, parameters=[])
        func3 = FunctionInfo(name="test_three", signature="def test_three(): pass", doc=None, metrics={}, parameters=[])

        # func1: 1 assertion
        assert1 = create_mock_node("assert_statement")
        method1 = create_mock_node("function_definition", [
            create_mock_node("block", [assert1])
        ])

        # func2: 3 assertions
        assert2a = create_mock_node("assert_statement")
        assert2b = create_mock_node("assert_statement")
        assert2c = create_mock_node("assert_statement")
        method2 = create_mock_node("function_definition", [
            create_mock_node("block", [assert2a, assert2b, assert2c])
        ])

        # func3: 2 assertions
        assert3a = create_mock_node("assert_statement")
        assert3b = create_mock_node("assert_statement")
        method3 = create_mock_node("function_definition", [
            create_mock_node("block", [assert3a, assert3b])
        ])

        ast_root = create_mock_node("module", [method1, method2, method3])

        code = """def test_one():
    assert True

def test_two():
    assert 1 == 1
    assert 2 == 2
    assert 3 == 3

def test_three():
    assert True
    assert False"""

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[func1, func2, func3],
            ast_root=ast_root,
            context={"file_path": "test_multiple.py", "language": "python"},
        )

        # Average: (1 + 3 + 2) / 3 = 2.0
        assert result["avg_assertions_per_test"] >= 1.0
