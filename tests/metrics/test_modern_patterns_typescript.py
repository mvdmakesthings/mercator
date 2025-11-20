"""
Tests for ModernPatternsExtractor - TypeScript patterns.

This module tests TypeScript modern pattern detection.
TypeScript uses the same modern patterns as JavaScript (arrow functions, const/let, etc.)
but with TypeScript-specific syntax (type annotations, interfaces, etc.).
"""

from typing import List
from unittest.mock import Mock


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "arrow_function")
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


class TestModernPatternsTypeScript:
    """Test suite for TypeScript modern pattern detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # TypeScript Detection Tests (2 tests)
    # ========================================================================

    def test_detect_typescript_from_context(self):
        """Test TypeScript detection from context."""
        result = self.extractor.extract(
            code="const test = (x: number): number => x * 2",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "typescript"},
        )

        # TypeScript uses same metrics as JavaScript
        assert "arrow_function_usage" in result
        assert "const_let_ratio" in result

    def test_integration_typescript_variant_handling(self):
        """Test that TypeScript uses JavaScript metrics."""
        # TypeScript should use same analysis as JavaScript
        arrow = create_mock_node("arrow_function")
        const_decl = create_mock_node("lexical_declaration")
        ast_root = create_mock_node("program", [arrow, const_decl])

        result = self.extractor.extract(
            code="const fn = (x: number): number => x * 2",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "typescript"},
        )

        # Should have JavaScript-style metrics
        assert "arrow_function_usage" in result
        assert "const_let_ratio" in result
        assert result["arrow_function_usage"] == 1
