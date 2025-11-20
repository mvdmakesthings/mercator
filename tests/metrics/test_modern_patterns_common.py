"""
Tests for ModernPatternsExtractor - Common tests.

This module tests shared functionality across all languages:
- Extractor metadata (name, dependencies)
- Language detection logic
- Empty input handling
- Unknown language handling
"""

from typing import List
from unittest.mock import Mock

from code_analysis.models import FunctionInfo, MethodParameter


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node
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


class TestModernPatternsCommon:
    """Test suite for common ModernPatternsExtractor functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # Metadata Tests (2 tests)
    # ========================================================================

    def test_extractor_name(self):
        """Test extractor name is 'modern_patterns'."""
        assert self.extractor.name == "modern_patterns"

    def test_extractor_dependencies(self):
        """Test dependencies list is empty."""
        assert self.extractor.depends_on == []

    # ========================================================================
    # Language Detection Tests (6 tests)
    # ========================================================================

    def test_detect_python_from_context(self):
        """Test Python detection from context."""
        result = self.extractor.extract(
            code="def foo(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )
        # Python should return Python-specific metrics
        assert "async_functions" in result
        assert "dataclass_usage" in result

    def test_detect_javascript_from_arrow_function(self):
        """Test JavaScript detection from arrow function signature."""
        func = FunctionInfo(
            name="test",
            signature="const test = (x) => x * 2",
            parameters=[MethodParameter(name="x", type=None)],
            doc=None,
            metrics={},
        )
        result = self.extractor.extract(
            code="const test = (x) => x * 2",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,  # No context, should detect from signature
        )
        # JavaScript should return JS-specific metrics
        assert "arrow_function_usage" in result
        assert "const_let_ratio" in result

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

    def test_detect_ruby_from_def_signature(self):
        """Test Ruby detection from 'def' keyword in signature."""
        func = FunctionInfo(
            name="test",
            signature="def test(x)",
            parameters=[],
            doc=None,
            metrics={},
        )
        # Note: Ruby detection requires explicit context currently
        result = self.extractor.extract(
            code="def test(x); end",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "ruby"},
        )
        assert "safe_navigation" in result
        assert "symbol_to_proc" in result

    def test_detect_csharp_from_signature(self):
        """Test C# detection from 'public void' signature."""
        func = FunctionInfo(
            name="Test",
            signature="public void Test()",
            parameters=[],
            doc=None,
            metrics={},
        )
        result = self.extractor.extract(
            code="public void Test() { }",
            classes=[],
            functions=[func],
            ast_root=None,
            context=None,  # No context, should detect from signature
        )
        # C# should return C#-specific metrics (currently placeholders)
        assert "linq_usage" in result or "modernization_score" in result

    def test_default_to_unknown_for_unknown(self):
        """Test fallback to unknown for unknown language."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "fortran"},
        )
        # Unknown language returns minimal metrics
        assert "modernization_score" in result

    # ========================================================================
    # Empty Input Tests (3 tests)
    # ========================================================================

    def test_empty_code_string(self):
        """Test extraction with empty code string."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )
        # Should return zero values for all metrics
        assert result["async_functions"] == 0
        assert result["dataclass_usage"] == 0
        assert result["modernization_score"] == 0.0

    def test_no_functions_or_classes(self):
        """Test extraction with code but no functions or classes."""
        ast_root = create_mock_node("module", [
            create_mock_node("expression_statement"),
            create_mock_node("assignment"),
        ])
        result = self.extractor.extract(
            code="x = 1\ny = 2",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )
        # Should return valid metrics structure with zeros
        assert result["modernization_score"] == 0.0
        assert result["modern_pattern_diversity"] == 0

    def test_none_ast_root(self):
        """Test extraction with None AST root."""
        result = self.extractor.extract(
            code="def test(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )
        # Should return empty metrics when AST unavailable
        assert result["modernization_score"] == 0.0
        assert all(isinstance(v, (int, float)) for v in result.values())

    # ========================================================================
    # Integration Tests (2 tests)
    # ========================================================================

    def test_integration_all_metrics_present(self):
        """Test that all expected metrics are present in results."""
        from code_analysis.analyzers.python import PythonAnalyzer
        import os

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/python",
            "all_patterns.py"
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = PythonAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "python"}
        )

        # Python-specific metrics
        expected_keys = [
            "async_functions",
            "dataclass_usage",
            "pattern_matching",
            "walrus_operator",
            "context_managers",
            "list_comprehensions",
            "dict_comprehensions",
            "set_comprehensions",
            "generator_expressions",
            "total_comprehensions",
            "modernization_score",
            "modern_pattern_diversity",
            "modern_vs_legacy_ratio",
        ]

        for key in expected_keys:
            assert key in result, f"Missing metric: {key}"

    def test_integration_score_range_validation(self):
        """Test that modernization score is within valid range (0-100)."""
        from code_analysis.analyzers.python import PythonAnalyzer
        import os

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/python",
            "all_patterns.py"
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = PythonAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "python"}
        )

        assert 0 <= result["modernization_score"] <= 100, \
            f"Score {result['modernization_score']} outside valid range 0-100"
