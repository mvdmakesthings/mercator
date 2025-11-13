"""
Tests for NestingDepthExtractor.

This module tests nesting depth calculation using AST traversal
to measure control flow structure depth.
"""

from unittest.mock import Mock

import pytest

from code_analysis.metrics.extractors.nesting_depth import NestingDepthExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class TestNestingDepthExtractor:
    """Test suite for NestingDepthExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = NestingDepthExtractor()

    def _create_mock_node(self, node_type: str, children: list = None):
        """Helper to create mock AST nodes."""
        node = Mock()
        node.type = node_type
        node.children = children if children is not None else []
        return node

    def test_extract_with_no_ast(self):
        """Test extraction when AST is not available."""
        func = FunctionInfo(
            name="testFunc",
            signature="def testFunc():",
            doc=None,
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

        # Should use estimation
        assert result["max_nesting_depth"] == 4
        assert result["avg_nesting_depth"] == 2.0

    def test_extract_empty_code(self):
        """Test extraction with no functions or classes."""
        ast_root = self._create_mock_node("program", [])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 0
        assert result["avg_nesting_depth"] == 0.0

    def test_extract_simple_method_no_nesting(self):
        """Test method with no control flow (depth 0)."""
        method_body = self._create_mock_node("block", [
            self._create_mock_node("expression_statement"),
            self._create_mock_node("return_statement"),
        ])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 0
        assert result["avg_nesting_depth"] == 0.0

    def test_extract_single_if_statement(self):
        """Test method with single if statement (depth 1)."""
        if_stmt = self._create_mock_node("if_statement", [
            self._create_mock_node("expression_statement"),
        ])
        method_body = self._create_mock_node("block", [if_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 1
        assert result["avg_nesting_depth"] == 1.0

    def test_extract_nested_if_statements(self):
        """Test method with nested if statements (depth 2)."""
        inner_if = self._create_mock_node("if_statement", [
            self._create_mock_node("expression_statement"),
        ])
        outer_if = self._create_mock_node("if_statement", [inner_if])
        method_body = self._create_mock_node("block", [outer_if])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 2
        assert result["avg_nesting_depth"] == 2.0

    def test_extract_deeply_nested_structures(self):
        """Test method with deep nesting (depth 5)."""
        # Build nested structure: if -> for -> while -> try -> if
        innermost_if = self._create_mock_node("if_statement", [
            self._create_mock_node("expression_statement"),
        ])
        try_stmt = self._create_mock_node("try_statement", [innermost_if])
        while_stmt = self._create_mock_node("while_statement", [try_stmt])
        for_stmt = self._create_mock_node("for_statement", [while_stmt])
        outer_if = self._create_mock_node("if_statement", [for_stmt])

        method_body = self._create_mock_node("block", [outer_if])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 5
        assert result["avg_nesting_depth"] == 5.0

    def test_extract_multiple_methods_different_depths(self):
        """Test multiple methods with different nesting depths."""
        # Method 1: depth 1
        method1_body = self._create_mock_node("block", [
            self._create_mock_node("if_statement"),
        ])
        method1 = self._create_mock_node("method_declaration", [method1_body])

        # Method 2: depth 3
        inner_if = self._create_mock_node("if_statement")
        middle_for = self._create_mock_node("for_statement", [inner_if])
        outer_while = self._create_mock_node("while_statement", [middle_for])
        method2_body = self._create_mock_node("block", [outer_while])
        method2 = self._create_mock_node("method_declaration", [method2_body])

        # Method 3: depth 0
        method3_body = self._create_mock_node("block", [
            self._create_mock_node("expression_statement"),
        ])
        method3 = self._create_mock_node("method_declaration", [method3_body])

        ast_root = self._create_mock_node("program", [method1, method2, method3])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 3
        # Average: (1 + 3 + 0) / 3 = 1.33
        assert result["avg_nesting_depth"] == 1.33

    def test_extract_switch_statement(self):
        """Test switch statement contributes to nesting."""
        switch_stmt = self._create_mock_node("switch_statement", [
            self._create_mock_node("case_statement"),
        ])
        method_body = self._create_mock_node("block", [switch_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # switch_statement + case_statement = depth 2
        assert result["max_nesting_depth"] == 2

    def test_extract_for_loop(self):
        """Test for loop contributes to nesting."""
        for_stmt = self._create_mock_node("for_statement", [
            self._create_mock_node("expression_statement"),
        ])
        method_body = self._create_mock_node("block", [for_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 1

    def test_extract_while_loop(self):
        """Test while loop contributes to nesting."""
        while_stmt = self._create_mock_node("while_statement", [
            self._create_mock_node("expression_statement"),
        ])
        method_body = self._create_mock_node("block", [while_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 1

    def test_extract_try_catch(self):
        """Test try-catch contributes to nesting."""
        catch_clause = self._create_mock_node("catch_clause", [
            self._create_mock_node("expression_statement"),
        ])
        try_stmt = self._create_mock_node("try_statement", [catch_clause])
        method_body = self._create_mock_node("block", [try_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # try_statement counts as 1, catch_clause counts as 1 = depth 2
        assert result["max_nesting_depth"] == 2

    def test_extract_lambda_function(self):
        """Test lambda/arrow functions contribute to nesting."""
        lambda_stmt = self._create_mock_node("lambda", [
            self._create_mock_node("if_statement"),
        ])
        method_body = self._create_mock_node("block", [lambda_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 2  # lambda + if

    def test_extract_python_function_definition(self):
        """Test Python function_definition node type."""
        if_stmt = self._create_mock_node("if_statement")
        func_body = self._create_mock_node("block", [if_stmt])
        func_node = self._create_mock_node("function_definition", [func_body])
        ast_root = self._create_mock_node("module", [func_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 1

    def test_extract_javascript_arrow_function(self):
        """Test JavaScript arrow_function node type."""
        if_stmt = self._create_mock_node("if_statement")
        func_body = self._create_mock_node("statement_block", [if_stmt])
        func_node = self._create_mock_node("arrow_function", [func_body])
        ast_root = self._create_mock_node("program", [func_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # arrow_function + if_statement = depth 2
        assert result["max_nesting_depth"] == 2

    def test_extract_mixed_control_structures(self):
        """Test method with various control structure types."""
        # if -> for -> switch -> while
        while_stmt = self._create_mock_node("while_statement")
        switch_stmt = self._create_mock_node("switch_statement", [while_stmt])
        for_stmt = self._create_mock_node("for_statement", [switch_stmt])
        if_stmt = self._create_mock_node("if_statement", [for_stmt])

        method_body = self._create_mock_node("block", [if_stmt])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 4

    def test_extract_method_with_multiple_branches(self):
        """Test method with multiple branches at same level."""
        # Two separate if statements (siblings, not nested)
        if1 = self._create_mock_node("if_statement")
        if2 = self._create_mock_node("if_statement")
        method_body = self._create_mock_node("block", [if1, if2])
        method_node = self._create_mock_node("method_declaration", [method_body])
        ast_root = self._create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        # Sibling structures don't increase depth
        assert result["max_nesting_depth"] == 1

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "nesting_depth"
        assert self.extractor.depends_on == []

    def test_averaging_rounds_correctly(self):
        """Test that average nesting is rounded to 2 decimal places."""
        # Create 3 methods with depths 1, 2, 3
        # Average: (1 + 2 + 3) / 3 = 2.00

        method1 = self._create_mock_node("method_declaration", [
            self._create_mock_node("block", [
                self._create_mock_node("if_statement"),
            ])
        ])

        method2 = self._create_mock_node("method_declaration", [
            self._create_mock_node("block", [
                self._create_mock_node("if_statement", [
                    self._create_mock_node("for_statement"),
                ])
            ])
        ])

        method3 = self._create_mock_node("method_declaration", [
            self._create_mock_node("block", [
                self._create_mock_node("if_statement", [
                    self._create_mock_node("for_statement", [
                        self._create_mock_node("while_statement"),
                    ])
                ])
            ])
        ])

        ast_root = self._create_mock_node("program", [method1, method2, method3])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_nesting_depth"] == 3
        assert result["avg_nesting_depth"] == 2.0
