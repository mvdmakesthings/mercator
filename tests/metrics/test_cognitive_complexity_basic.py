"""
Tests for CognitiveComplexityExtractor - Basic Functionality.

This module tests the basic cognitive complexity calculation including
metadata, empty cases, and simple scenarios.

Cognitive complexity differs from cyclomatic complexity by:
- Adding nesting penalties (deeper nesting = more complexity)
- Not counting else/elif/catch as additional complexity
- Penalizing recursion and breaks in linear flow

Based on the Cognitive Complexity white paper by G. Ann Campbell (SonarSource).
"""

from unittest.mock import Mock
from typing import List


from code_analysis.models import ClassInfo, FunctionInfo


def create_mock_node(node_type: str, children: List = None):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "if_statement", "for_loop")
        children: Optional list of child nodes

    Returns:
        Mock object representing a Tree-sitter AST node
    """
    node = Mock()
    node.type = node_type
    node.children = children if children is not None else []
    node.text = b""
    return node


class TestCognitiveComplexityBasic:
    """Test suite for basic CognitiveComplexityExtractor functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        # Import here to avoid circular dependencies and to allow mocking
        from code_analysis.metrics.extractors.cognitive import CognitiveComplexityExtractor
        self.extractor = CognitiveComplexityExtractor()

    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "cognitive_complexity"
        assert self.extractor.depends_on == []

    def test_empty_code(self):
        """Test extraction with no functions or classes."""
        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_cognitive_complexity"] == 0
        assert result["avg_cognitive_complexity"] == 0.0
        assert result["cognitive_complexity_per_class"] == {}
        assert result["cognitive_complexity_per_method"] == {}
        assert result["high_cognitive_functions_count"] == 0

    def test_no_functions(self):
        """Test extraction with code but no functions."""
        ast_root = create_mock_node("program", [
            create_mock_node("expression_statement"),
            create_mock_node("variable_declaration"),
        ])

        result = self.extractor.extract(
            code="var x = 1;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_cognitive_complexity"] == 0
        assert result["avg_cognitive_complexity"] == 0.0

    def test_simple_linear_code(self):
        """Test function with no complexity (score = 0)."""
        func = FunctionInfo(
            name="simple_func",
            signature="def simple_func(): pass",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Simple linear code with no control flow
        method_body = create_mock_node("block", [
            create_mock_node("expression_statement"),
            create_mock_node("return_statement"),
        ])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def simple_func():\n    return 42",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["max_cognitive_complexity"] == 0
        assert result["avg_cognitive_complexity"] == 0.0
        assert result["cognitive_complexity_per_method"]["simple_func"] == 0

    def test_no_ast_fallback(self):
        """Test graceful degradation when AST is not available."""
        func = FunctionInfo(
            name="test_func",
            signature="def test_func(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        result = self.extractor.extract(
            code="def test_func():\n    if x:\n        return True",
            classes=[],
            functions=[func],
            ast_root=None,  # No AST provided
            context=None,
        )

        # Should fall back to estimation
        assert "max_cognitive_complexity" in result
        assert "avg_cognitive_complexity" in result
        # Estimates should be reasonable (not 0)
        assert result["max_cognitive_complexity"] > 0
        assert result["avg_cognitive_complexity"] > 0

    def test_empty_class(self):
        """Test class with no methods."""
        cls = ClassInfo(
            name="EmptyClass",
            doc=None,
            methods=[],
            fields=None,
            bases=None,
        )

        ast_root = create_mock_node("module", [
            create_mock_node("class_definition", [])
        ])

        result = self.extractor.extract(
            code="class EmptyClass:\n    pass",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_class"]["EmptyClass"] == 0
        assert result["max_cognitive_complexity"] == 0
        assert result["avg_cognitive_complexity"] == 0.0

    def test_aggregation_metrics(self):
        """Test that all expected aggregation metrics are calculated."""
        func1 = FunctionInfo(
            name="func1",
            signature="def func1(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )
        func2 = FunctionInfo(
            name="func2",
            signature="def func2(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        cls = ClassInfo(
            name="MyClass",
            doc=None,
            methods=[method1],
            fields=None,
            bases=None,
        )

        # func1: if (1)
        if1 = create_mock_node("if_statement")
        m1 = create_mock_node("function_definition", [create_mock_node("block", [if1])])

        # func2: for with nested if (1 + 2 = 3)
        nested_if = create_mock_node("if_statement")
        for_loop = create_mock_node("for_statement", [nested_if])
        m2 = create_mock_node("function_definition", [create_mock_node("block", [for_loop])])

        # method1: while (1)
        while_loop = create_mock_node("while_statement")
        m3 = create_mock_node("function_definition", [create_mock_node("block", [while_loop])])

        class_node = create_mock_node("class_definition", [m3])
        ast_root = create_mock_node("module", [m1, m2, class_node])

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func1, func2],
            ast_root=ast_root,
            context=None,
        )

        # Verify all expected keys are present
        assert "max_cognitive_complexity" in result
        assert "avg_cognitive_complexity" in result
        assert "cognitive_complexity_per_method" in result
        assert "cognitive_complexity_per_class" in result
        assert "high_cognitive_functions_count" in result

        # Verify values
        assert result["max_cognitive_complexity"] == 3
        assert result["avg_cognitive_complexity"] == 1.67  # (1 + 3 + 1) / 3
        assert result["cognitive_complexity_per_method"]["func1"] == 1
        assert result["cognitive_complexity_per_method"]["func2"] == 3
        assert result["cognitive_complexity_per_method"]["MyClass.method1"] == 1
        assert result["cognitive_complexity_per_class"]["MyClass"] == 1

    def test_averaging_rounds_correctly(self):
        """Test that average cognitive complexity is rounded to 2 decimal places."""
        func1 = FunctionInfo(name="f1", signature="def f1(): ...", doc=None, metrics={}, parameters=[])
        func2 = FunctionInfo(name="f2", signature="def f2(): ...", doc=None, metrics={}, parameters=[])
        func3 = FunctionInfo(name="f3", signature="def f3(): ...", doc=None, metrics={}, parameters=[])

        # f1: complexity 2
        m1 = create_mock_node("function_definition", [
            create_mock_node("block", [
                create_mock_node("if_statement"),
                create_mock_node("if_statement"),
            ])
        ])

        # f2: complexity 3
        nested_if = create_mock_node("if_statement")
        outer_if = create_mock_node("if_statement", [nested_if])
        m2 = create_mock_node("function_definition", [create_mock_node("block", [outer_if])])

        # f3: complexity 1
        m3 = create_mock_node("function_definition", [
            create_mock_node("block", [create_mock_node("if_statement")])
        ])

        ast_root = create_mock_node("module", [m1, m2, m3])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3],
            ast_root=ast_root,
            context=None,
        )

        # (2 + 3 + 1) / 3 = 2.0
        assert result["avg_cognitive_complexity"] == 2.0
        assert isinstance(result["avg_cognitive_complexity"], float)
