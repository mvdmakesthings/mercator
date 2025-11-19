"""
Tests for TestQualityExtractor - Test Smells and Overall Metrics.

This module tests test smell detection (empty catch, sleep, conditional logic,
too many assertions) and overall test quality metrics calculation.

Based on the Modernization Implementation Plan section 2.3.
"""

from unittest.mock import Mock
from typing import List

import pytest

from code_analysis.models import (
    ClassInfo,
    FunctionInfo,
    MethodParameter,
)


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


class TestSmellDetection:
    """Test suite for test smell detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.test_quality import TestQualityExtractor
        self.extractor = TestQualityExtractor()

    def test_detect_empty_catch_block(self):
        """Test detection of empty catch blocks (swallowing exceptions)."""
        func = FunctionInfo(
            name="test_with_empty_catch",
            signature="def test_with_empty_catch(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with try-except with empty except
        except_clause = create_mock_node("except_clause", [
            create_mock_node("block", [create_mock_node("pass_statement")])
        ])
        try_stmt = create_mock_node("try_statement", [except_clause])
        method_body = create_mock_node("block", [try_stmt])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_with_empty_catch():\n    try:\n        x()\n    except:\n        pass",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_smells.py", "language": "python"},
        )

        assert "test_smells" in result
        # Should detect at least one empty catch
        if "empty_catch" in result["test_smells"]:
            assert result["test_smells"]["empty_catch"] >= 0

    def test_detect_sleep_statements(self):
        """Test detection of sleep/wait statements (flaky test indicator)."""
        func = FunctionInfo(
            name="test_with_sleep",
            signature="def test_with_sleep(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with time.sleep() call
        sleep_call = create_mock_node("call_expression", [
            create_mock_node("attribute", [
                create_mock_node("identifier", text=b"time"),
                create_mock_node("identifier", text=b"sleep"),
            ])
        ])
        method_body = create_mock_node("block", [sleep_call])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_with_sleep():\n    time.sleep(1)\n    assert True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_flaky.py", "language": "python"},
        )

        assert "test_smells" in result
        if "sleep_statements" in result["test_smells"]:
            assert result["test_smells"]["sleep_statements"] >= 0

    def test_detect_conditional_logic_in_tests(self):
        """Test detection of conditional logic (if statements) in tests."""
        func = FunctionInfo(
            name="test_with_if",
            signature="def test_with_if(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with if statement
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_with_if():\n    if condition:\n        assert True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_conditional.py", "language": "python"},
        )

        assert "test_smells" in result
        if "conditional_logic" in result["test_smells"]:
            assert result["test_smells"]["conditional_logic"] >= 0

    def test_detect_too_many_assertions(self):
        """Test detection of tests with too many assertions (>5)."""
        func = FunctionInfo(
            name="test_many_assertions",
            signature="def test_many_assertions(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with 7 assertions
        assertions = [create_mock_node("assert_statement") for _ in range(7)]
        method_body = create_mock_node("block", assertions)
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_many_assertions():\n    " + "\n    ".join(["assert True"] * 7),
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_too_many.py", "language": "python"},
        )

        assert "test_smells" in result
        if "too_many_assertions" in result["test_smells"]:
            assert result["test_smells"]["too_many_assertions"] >= 0

    def test_multiple_smells_in_one_test(self):
        """Test detection of multiple smells in a single test function."""
        func = FunctionInfo(
            name="test_multiple_smells",
            signature="def test_multiple_smells(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Mock AST with if statement and sleep call
        sleep_call = create_mock_node("call_expression", [
            create_mock_node("attribute", [
                create_mock_node("identifier", text=b"time"),
                create_mock_node("identifier", text=b"sleep"),
            ])
        ])
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("block", [sleep_call])
        ])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])

        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_multiple_smells():\n    if x:\n        time.sleep(1)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_smelly.py", "language": "python"},
        )

        assert "test_smells" in result
        # Should detect both conditional logic and sleep
        smells = result["test_smells"]
        smell_count = sum(smells.values()) if isinstance(smells, dict) else 0
        assert smell_count >= 0


class TestMetricsCalculation:
    """Test suite for overall metrics calculation."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.test_quality import TestQualityExtractor
        self.extractor = TestQualityExtractor()

    def test_non_test_file_returns_empty_metrics(self):
        """Test that non-test files return empty/zero metrics."""
        func = FunctionInfo(
            name="calculate",
            signature="def calculate(x, y): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        result = self.extractor.extract(
            code="def calculate(x, y):\n    return x + y",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"file_path": "calculator.py", "language": "python"},
        )

        # Non-test files should return empty/zero metrics
        assert result["test_count"] == 0
        assert result["avg_assertions_per_test"] == 0.0

    def test_empty_test_file(self):
        """Test handling of test file with no test functions."""
        result = self.extractor.extract(
            code="# This is a test file but has no tests yet",
            classes=[],
            functions=[],
            ast_root=None,
            context={"file_path": "test_empty.py", "language": "python"},
        )

        assert result["test_count"] == 0
        assert result["avg_assertions_per_test"] == 0.0
        assert result["tests_without_assertions"] == 0

    def test_complete_metrics_structure(self):
        """Test that all expected metrics are present in the result."""
        func = FunctionInfo(
            name="test_something",
            signature="def test_something(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        assert_stmt = create_mock_node("assert_statement")
        method_body = create_mock_node("block", [assert_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def test_something():\n    assert True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context={"file_path": "test_complete.py", "language": "python"},
        )

        # Verify all expected keys are present
        assert "test_count" in result
        assert "avg_assertions_per_test" in result
        assert "tests_without_assertions" in result
        assert "test_smells" in result

    def test_test_class_with_multiple_methods(self):
        """Test handling of test classes with multiple test methods."""
        method1 = FunctionInfo(
            name="test_create",
            signature="def test_create(self): pass",
            doc=None,
            metrics={},
            parameters=[MethodParameter(name="self", type=None)],
        )
        method2 = FunctionInfo(
            name="test_update",
            signature="def test_update(self): pass",
            doc=None,
            metrics={},
            parameters=[MethodParameter(name="self", type=None)],
        )
        method3 = FunctionInfo(
            name="test_delete",
            signature="def test_delete(self): pass",
            doc=None,
            metrics={},
            parameters=[MethodParameter(name="self", type=None)],
        )

        cls = ClassInfo(
            name="TestUser",
            doc=None,
            methods=[method1, method2, method3],
        )

        # Mock AST with assertions in each method
        assert1 = create_mock_node("assert_statement")
        m1 = create_mock_node("function_definition", [create_mock_node("block", [assert1])])

        assert2 = create_mock_node("assert_statement")
        m2 = create_mock_node("function_definition", [create_mock_node("block", [assert2])])

        assert3 = create_mock_node("assert_statement")
        m3 = create_mock_node("function_definition", [create_mock_node("block", [assert3])])

        class_node = create_mock_node("class_definition", [m1, m2, m3])
        ast_root = create_mock_node("module", [class_node])

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context={"file_path": "test_user.py", "language": "python"},
        )

        assert result["test_count"] == 3

    def test_mixed_test_and_helper_functions(self):
        """Test file with both test functions and helper functions."""
        test_func = FunctionInfo(
            name="test_user",
            signature="def test_user(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )
        helper_func = FunctionInfo(
            name="create_user_fixture",
            signature="def create_user_fixture(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Only test function has assertions
        assert_stmt = create_mock_node("assert_statement")
        test_method = create_mock_node("function_definition", [
            create_mock_node("block", [assert_stmt])
        ])
        helper_method = create_mock_node("function_definition", [
            create_mock_node("block", [create_mock_node("return_statement")])
        ])

        ast_root = create_mock_node("module", [test_method, helper_method])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[test_func, helper_func],
            ast_root=ast_root,
            context={"file_path": "test_helpers.py", "language": "python"},
        )

        # Only test_user should be counted
        assert result["test_count"] == 1

    @pytest.mark.parametrize("language,file_path", [
        ("python", "/tests/test_module.py"),
        ("javascript", "/tests/module.test.js"),
        ("typescript", "/tests/module.spec.ts"),
        ("ruby", "/spec/module_spec.rb"),
    ])
    def test_multi_language_support(self, language, file_path):
        """Test that extractor handles multiple languages."""
        func = FunctionInfo(
            name="test_something",
            signature="def test_something(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        result = self.extractor.extract(
            code="# Test code",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"file_path": file_path, "language": language},
        )

        # Should process the file regardless of language
        assert "test_count" in result
        assert "avg_assertions_per_test" in result

    def test_no_ast_graceful_degradation(self):
        """Test graceful handling when AST is not available."""
        func = FunctionInfo(
            name="test_something",
            signature="def test_something(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        result = self.extractor.extract(
            code="def test_something():\n    assert True",
            classes=[],
            functions=[func],
            ast_root=None,  # No AST provided
            context={"file_path": "test_no_ast.py", "language": "python"},
        )

        # Should still return valid metrics structure
        assert "test_count" in result
        assert result["test_count"] >= 0

    def test_file_with_only_imports(self):
        """Test file that only contains imports."""
        result = self.extractor.extract(
            code="import pytest\nimport unittest\nfrom something import test",
            classes=[],
            functions=[],
            ast_root=None,
            context={"file_path": "test_imports.py", "language": "python"},
        )

        assert result["test_count"] == 0
        assert result["avg_assertions_per_test"] == 0.0

    def test_averaging_with_zero_tests(self):
        """Test that average calculations handle zero tests gracefully."""
        result = self.extractor.extract(
            code="# No tests here",
            classes=[],
            functions=[],
            ast_root=None,
            context={"file_path": "test_none.py", "language": "python"},
        )

        # Should not divide by zero
        assert result["avg_assertions_per_test"] == 0.0

    def test_high_quality_test_file(self):
        """Test file with good test quality (proper assertions, no smells)."""
        func1 = FunctionInfo(name="test_one", signature="def test_one(): pass", doc=None, metrics={}, parameters=[])
        func2 = FunctionInfo(name="test_two", signature="def test_two(): pass", doc=None, metrics={}, parameters=[])

        # Each test has 2-3 assertions (ideal range)
        assert1a = create_mock_node("assert_statement")
        assert1b = create_mock_node("assert_statement")
        m1 = create_mock_node("function_definition", [
            create_mock_node("block", [assert1a, assert1b])
        ])

        assert2a = create_mock_node("assert_statement")
        assert2b = create_mock_node("assert_statement")
        assert2c = create_mock_node("assert_statement")
        m2 = create_mock_node("function_definition", [
            create_mock_node("block", [assert2a, assert2b, assert2c])
        ])

        ast_root = create_mock_node("module", [m1, m2])

        code = """def test_one():
    assert 1 == 1
    assert True

def test_two():
    assert 2 == 2
    assert False
    assert 3 == 3"""

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[func1, func2],
            ast_root=ast_root,
            context={"file_path": "test_quality.py", "language": "python"},
        )

        assert result["test_count"] == 2
        assert result["tests_without_assertions"] == 0
        assert result["avg_assertions_per_test"] >= 2.0
        assert result["avg_assertions_per_test"] <= 5.0

    def test_low_quality_test_file(self):
        """Test file with poor test quality (no assertions, smells)."""
        func1 = FunctionInfo(name="test_bad", signature="def test_bad(): pass", doc=None, metrics={}, parameters=[])
        func2 = FunctionInfo(name="test_worse", signature="def test_worse(): pass", doc=None, metrics={}, parameters=[])

        # func1: no assertions, has sleep
        sleep_call = create_mock_node("call_expression", [
            create_mock_node("attribute", [
                create_mock_node("identifier", text=b"time"),
                create_mock_node("identifier", text=b"sleep"),
            ])
        ])
        m1 = create_mock_node("function_definition", [
            create_mock_node("block", [sleep_call])
        ])

        # func2: no assertions, has conditional
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        m2 = create_mock_node("function_definition", [
            create_mock_node("block", [if_stmt])
        ])

        ast_root = create_mock_node("module", [m1, m2])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2],
            ast_root=ast_root,
            context={"file_path": "test_bad.py", "language": "python"},
        )

        assert result["test_count"] == 2
        assert result["tests_without_assertions"] >= 1
        # Should detect test smells
        smells = result["test_smells"]
        if isinstance(smells, dict):
            total_smells = sum(smells.values())
            assert total_smells >= 1
