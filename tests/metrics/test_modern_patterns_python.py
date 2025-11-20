"""
Tests for ModernPatternsExtractor - Python patterns.

This module tests Python 3.8+ modern pattern detection:
- Async functions (async def)
- Dataclasses (@dataclass decorator)
- Pattern matching (match/case statements, Python 3.10+)
- Walrus operator (:=, Python 3.8+)
- Context managers (with statements)
- Comprehensions (list, dict, set, generator)
"""

import os
from typing import List
from unittest.mock import Mock

import pytest

from code_analysis.models import ClassInfo, FunctionInfo


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "async", "decorator")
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


class TestModernPatternsPython:
    """Test suite for Python modern pattern detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # Python Pattern Tests (10 unit tests)
    # ========================================================================

    def test_python_async_function_detection(self):
        """Test detection of async def functions."""
        async_child = create_mock_node("async", text=b"async")
        func_def = create_mock_node("function_definition", [async_child])
        ast_root = create_mock_node("module", [func_def])

        result = self.extractor.extract(
            code="async def fetch(): pass",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["async_functions"] == 1

    def test_python_dataclass_detection(self):
        """Test detection of @dataclass decorator."""
        decorator = create_mock_node("decorator", text=b"@dataclass")
        class_def = create_mock_node("class_definition", [decorator])
        ast_root = create_mock_node("module", [class_def])

        result = self.extractor.extract(
            code="@dataclass\nclass User: pass",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["dataclass_usage"] == 1

    def test_python_pattern_matching_detection(self):
        """Test detection of match/case statements (Python 3.10+)."""
        match_stmt = create_mock_node("match_statement", [
            create_mock_node("case_clause"),
        ])
        ast_root = create_mock_node("module", [match_stmt])

        result = self.extractor.extract(
            code="match x:\n    case 1:\n        pass",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["pattern_matching"] == 1

    def test_python_walrus_operator_detection(self):
        """Test detection of walrus operator := (Python 3.8+)."""
        named_expr = create_mock_node("named_expression")
        if_stmt = create_mock_node("if_statement", [named_expr])
        ast_root = create_mock_node("module", [if_stmt])

        result = self.extractor.extract(
            code="if (n := len(items)) > 0: pass",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["walrus_operator"] == 1

    def test_python_context_manager_detection(self):
        """Test detection of with statements."""
        with_stmt = create_mock_node("with_statement", [
            create_mock_node("block"),
        ])
        ast_root = create_mock_node("module", [with_stmt])

        result = self.extractor.extract(
            code="with open('file') as f: pass",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["context_managers"] == 1

    def test_python_list_comprehension_detection(self):
        """Test detection of list comprehensions."""
        list_comp = create_mock_node("list_comprehension")
        ast_root = create_mock_node("module", [list_comp])

        result = self.extractor.extract(
            code="[x*2 for x in range(10)]",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["list_comprehensions"] == 1
        assert result["total_comprehensions"] == 1

    def test_python_dict_comprehension_detection(self):
        """Test detection of dict comprehensions."""
        dict_comp = create_mock_node("dictionary_comprehension")
        ast_root = create_mock_node("module", [dict_comp])

        result = self.extractor.extract(
            code="{k: v for k, v in items}",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["dict_comprehensions"] == 1
        assert result["total_comprehensions"] == 1

    def test_python_set_comprehension_detection(self):
        """Test detection of set comprehensions."""
        set_comp = create_mock_node("set_comprehension")
        ast_root = create_mock_node("module", [set_comp])

        result = self.extractor.extract(
            code="{x for x in items}",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["set_comprehensions"] == 1
        assert result["total_comprehensions"] == 1

    def test_python_generator_expression_detection(self):
        """Test detection of generator expressions."""
        gen_expr = create_mock_node("generator_expression")
        ast_root = create_mock_node("module", [gen_expr])

        result = self.extractor.extract(
            code="(x*2 for x in range(10))",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        assert result["generator_expressions"] == 1
        assert result["total_comprehensions"] == 1

    def test_python_modernization_score_calculation(self):
        """Test Python modernization score calculation with multiple patterns."""
        # Build AST with multiple modern patterns
        async_func = create_mock_node("function_definition", [
            create_mock_node("async", text=b"async")
        ])
        dataclass_decorator = create_mock_node("decorator", text=b"@dataclass")
        match_stmt = create_mock_node("match_statement")
        walrus = create_mock_node("named_expression")
        with_stmt = create_mock_node("with_statement")
        list_comp = create_mock_node("list_comprehension")

        ast_root = create_mock_node("module", [
            async_func,
            dataclass_decorator,
            match_stmt,
            walrus,
            with_stmt,
            list_comp,
        ])

        result = self.extractor.extract(
            code="# Code with modern patterns",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "python"},
        )

        # Should have high modernization score with 6 pattern types used
        assert result["modernization_score"] > 0
        assert result["modern_pattern_diversity"] == 6

    # ========================================================================
    # Integration Tests (4 tests)
    # ========================================================================

    def _analyze_python_fixture(self, fixture_name: str):
        """Helper to analyze a Python fixture file."""
        from code_analysis.analyzers.python import PythonAnalyzer

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/python",
            fixture_name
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

        return result, classes, functions

    def test_integration_python_all_patterns(self):
        """Test analysis of Python file with all modern patterns."""
        result, classes, functions = self._analyze_python_fixture("all_patterns.py")

        # Verify all pattern types detected
        assert result["async_functions"] >= 3, "Expected at least 3 async functions"
        assert result["dataclass_usage"] >= 2, "Expected at least 2 dataclasses"
        assert result["pattern_matching"] >= 2, "Expected at least 2 pattern matches"
        assert result["walrus_operator"] >= 4, "Expected at least 4 walrus operators"
        assert result["context_managers"] >= 2, "Expected at least 2 context managers"
        assert result["list_comprehensions"] >= 4, "Expected at least 4 list comprehensions"
        assert result["modernization_score"] > 45, "Expected high modernization score"

    def test_integration_python_legacy_code(self):
        """Test analysis of Python file with legacy patterns."""
        result, classes, functions = self._analyze_python_fixture("legacy_code.py")

        # Legacy code should have low or zero modern pattern usage
        assert result["modernization_score"] < 30, "Expected low modernization score for legacy code"
        assert result["modern_pattern_diversity"] < 3, "Expected low pattern diversity"

    def test_integration_with_real_analyzers(self):
        """Test integration with real language analyzers (not mocks)."""
        # This test verifies end-to-end flow with actual Tree-sitter parsing
        from code_analysis.analyzers.python import PythonAnalyzer

        code = """
import asyncio
from dataclasses import dataclass

@dataclass
class User:
    name: str

async def fetch():
    return [x for x in range(10)]
"""

        analyzer = PythonAnalyzer("test.py", code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "python"}
        )

        # Should detect patterns
        assert result["async_functions"] == 1
        assert result["dataclass_usage"] == 1
        assert result["list_comprehensions"] == 1

    def test_integration_multi_file_analysis(self):
        """Test analyzing multiple fixture files in sequence."""
        results = []

        for fixture in ["async_functions.py", "dataclasses.py", "comprehensions.py"]:
            result, _, _ = self._analyze_python_fixture(fixture)
            results.append(result)

        # Each file should have its specific patterns
        assert results[0]["async_functions"] > 0, "async_functions.py should have async functions"
        assert results[1]["dataclass_usage"] > 0, "dataclasses.py should have dataclasses"
        assert results[2]["total_comprehensions"] > 0, "comprehensions.py should have comprehensions"
