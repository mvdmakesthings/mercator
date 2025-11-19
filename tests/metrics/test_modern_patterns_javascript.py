"""
Tests for ModernPatternsExtractor - JavaScript patterns.

This module tests JavaScript ES2022+ modern pattern detection:
- Arrow functions (=> syntax)
- const/let declarations vs var
- Async/await
- Destructuring (object and array patterns)
- Spread operator (... syntax)
- Optional chaining (?. operator)
"""

import os
from typing import List
from unittest.mock import Mock

import pytest


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "arrow_function", "lexical_declaration")
        children: Optional list of child nodes
        text: Optional text content as bytes

    Returns:
        Mock object representing a Tree-sitter AST node
    """
    node = Mock()
    node.type = node_type
    node.children = children if children is not None else []
    node.text = text
    return node


class TestModernPatternsJavaScript:
    """Test suite for JavaScript modern pattern detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # JavaScript Pattern Tests (10 unit tests)
    # ========================================================================

    def test_javascript_arrow_function_detection(self):
        """Test detection of arrow functions."""
        arrow_func = create_mock_node("arrow_function")
        ast_root = create_mock_node("program", [arrow_func])

        result = self.extractor.extract(
            code="const fn = (x) => x * 2",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        assert result["arrow_function_usage"] == 1

    def test_javascript_const_let_ratio_calculation(self):
        """Test const/let ratio calculation (modern vs var)."""
        # 3 const/let declarations, 1 var declaration
        lex_decl1 = create_mock_node("lexical_declaration")  # const/let
        lex_decl2 = create_mock_node("lexical_declaration")
        lex_decl3 = create_mock_node("lexical_declaration")
        var_decl = create_mock_node("variable_declaration")  # var

        ast_root = create_mock_node("program", [lex_decl1, lex_decl2, lex_decl3, var_decl])

        result = self.extractor.extract(
            code="const a=1; let b=2; const c=3; var d=4;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        # 3 const/let out of 4 total = 75%
        assert result["const_let_ratio"] == pytest.approx(75.0)

    def test_javascript_async_await_detection(self):
        """Test detection of async/await usage."""
        # async keyword in function
        async_modifier = create_mock_node("async")
        func_decl = create_mock_node("function_declaration", [async_modifier])
        # await expression
        await_expr = create_mock_node("await_expression")

        ast_root = create_mock_node("program", [func_decl, await_expr])

        result = self.extractor.extract(
            code="async function test() { await fetch(); }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        # 1 async + 1 await = 2
        assert result["async_await_usage"] == 2

    def test_javascript_object_destructuring_detection(self):
        """Test detection of object destructuring patterns."""
        obj_pattern = create_mock_node("object_pattern")
        ast_root = create_mock_node("program", [obj_pattern])

        result = self.extractor.extract(
            code="const { name, age } = user;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        assert result["destructuring_usage"] == 1

    def test_javascript_array_destructuring_detection(self):
        """Test detection of array destructuring patterns."""
        array_pattern = create_mock_node("array_pattern")
        ast_root = create_mock_node("program", [array_pattern])

        result = self.extractor.extract(
            code="const [first, second] = items;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        assert result["destructuring_usage"] == 1

    def test_javascript_spread_in_arrays(self):
        """Test detection of spread operator in arrays."""
        spread1 = create_mock_node("spread_element")
        spread2 = create_mock_node("spread_element")
        ast_root = create_mock_node("program", [spread1, spread2])

        result = self.extractor.extract(
            code="const arr = [...a, ...b];",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        assert result["spread_operator"] == 2

    def test_javascript_spread_in_objects(self):
        """Test detection of spread operator in objects."""
        spread = create_mock_node("spread_element")
        ast_root = create_mock_node("program", [spread])

        result = self.extractor.extract(
            code="const obj = { ...defaults, name: 'test' };",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        assert result["spread_operator"] == 1

    def test_javascript_optional_chaining_detection(self):
        """Test detection of optional chaining operator (?.)."""
        # Test with code-based detection (fallback)
        result = self.extractor.extract(
            code="const name = user?.profile?.name;",
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "javascript"},
        )

        assert result["optional_chaining"] == 2  # Two ?. operators

    def test_javascript_modernization_score(self):
        """Test JavaScript modernization score calculation."""
        # Build comprehensive modern JS example
        arrow = create_mock_node("arrow_function")
        const_decl = create_mock_node("lexical_declaration")
        async_mod = create_mock_node("async")
        func = create_mock_node("function_declaration", [async_mod])
        await_expr = create_mock_node("await_expression")
        obj_pattern = create_mock_node("object_pattern")
        spread = create_mock_node("spread_element")

        ast_root = create_mock_node("program", [
            arrow, const_decl, func, await_expr, obj_pattern, spread
        ])

        result = self.extractor.extract(
            code="const fn = async (x) => { const {a} = await fetch(); return {...x}; }; const y = user?.name;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        # Should have high modernization score
        assert result["modernization_score"] > 50

    def test_javascript_legacy_var_detection(self):
        """Test that legacy 'var' usage lowers const/let ratio."""
        # All var declarations
        var1 = create_mock_node("variable_declaration")
        var2 = create_mock_node("variable_declaration")
        var3 = create_mock_node("variable_declaration")

        ast_root = create_mock_node("program", [var1, var2, var3])

        result = self.extractor.extract(
            code="var a=1; var b=2; var c=3;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "javascript"},
        )

        # 0 const/let out of 3 total = 0%
        assert result["const_let_ratio"] == 0.0

    # ========================================================================
    # Integration Tests (1 test)
    # ========================================================================

    def _analyze_javascript_fixture(self, fixture_name: str):
        """Helper to analyze a JavaScript fixture file."""
        from code_analysis.analyzers.javascript import JavaScriptAnalyzer

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/javascript",
            fixture_name
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = JavaScriptAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "javascript"}
        )

        return result, classes, functions

    def test_integration_javascript_complex_example(self):
        """Test analysis of JavaScript file with complex modern patterns."""
        result, classes, functions = self._analyze_javascript_fixture("complex_example.js")

        # Verify JavaScript modern patterns
        assert result["arrow_function_usage"] >= 6, "Expected at least 6 arrow functions"
        assert result["const_let_ratio"] > 80, "Expected high const/let ratio"
        assert result["async_await_usage"] >= 4, "Expected async/await usage"
        assert result["destructuring_usage"] >= 4, "Expected destructuring patterns"
        assert result["optional_chaining"] >= 3, "Expected optional chaining"
        assert result["spread_operator"] >= 4, "Expected spread operator usage"
        assert result["modernization_score"] > 60, "Expected high modernization score"
