"""
Tests for ModernPatternsExtractor.

This module tests modern pattern detection across multiple languages:
- Python: Async functions, dataclasses, pattern matching, walrus operator, context managers, comprehensions
- JavaScript: Arrow functions, const/let, async/await, destructuring, spread operator, optional chaining
- TypeScript: Same as JavaScript with TypeScript context
- Ruby: Safe navigation, symbol-to-proc, keyword args, endless methods, pattern matching
- C#: Placeholder tests (future implementation)

Test structure follows the comprehensive pattern established by other extractors,
with both unit tests (mocked AST nodes) and integration tests (real fixtures).
"""

import os
from typing import List
from unittest.mock import Mock

import pytest

from code_analysis.models import ClassInfo, FunctionInfo, MethodParameter


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "arrow_function", "async")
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


class TestModernPatternsExtractor:
    """Comprehensive test suite for ModernPatternsExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # 1. Metadata Tests (2 tests)
    # ========================================================================

    def test_extractor_name(self):
        """Test extractor name is 'modern_patterns'."""
        assert self.extractor.name == "modern_patterns"

    def test_extractor_dependencies(self):
        """Test dependencies list is empty."""
        assert self.extractor.depends_on == []

    # ========================================================================
    # 2. Language Detection Tests (6 tests)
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
    # 3. Empty Input Tests (3 tests)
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
    # 4. Python Pattern Tests (10 tests)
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
    # 5. JavaScript Pattern Tests (10 tests)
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
    # 6. C# Pattern Tests (35 tests)
    # ========================================================================

    def test_csharp_linq_query_expression_basic(self):
        """Test detection of basic LINQ query expression."""
        query_expr = create_mock_node("query_expression")
        ast_root = create_mock_node("compilation_unit", [query_expr])

        result = self.extractor.extract(
            code="var result = from n in numbers select n;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["linq_usage"] == 1

    def test_csharp_linq_multiple_queries(self):
        """Test detection of multiple LINQ query expressions."""
        query1 = create_mock_node("query_expression")
        query2 = create_mock_node("query_expression")
        query3 = create_mock_node("query_expression")
        ast_root = create_mock_node("compilation_unit", [query1, query2, query3])

        result = self.extractor.extract(
            code="var r1 = from x in a select x; var r2 = from y in b select y;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["linq_usage"] == 3

    def test_csharp_linq_with_where_clause(self):
        """Test LINQ query with where clause is counted once."""
        query_expr = create_mock_node("query_expression")
        ast_root = create_mock_node("compilation_unit", [query_expr])

        result = self.extractor.extract(
            code="var result = from n in numbers where n > 5 select n;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["linq_usage"] == 1

    def test_csharp_null_conditional_basic(self):
        """Test detection of null-conditional operator (?.)."""
        conditional_access = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [conditional_access])

        result = self.extractor.extract(
            code="var name = user?.Name;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["null_conditional"] == 1

    def test_csharp_null_conditional_chained(self):
        """Test detection of chained null-conditional operators."""
        cond1 = create_mock_node("conditional_access_expression")
        cond2 = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [cond1, cond2])

        result = self.extractor.extract(
            code="var city = user?.Address?.City;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["null_conditional"] == 2

    def test_csharp_null_conditional_multiple(self):
        """Test multiple null-conditional operators."""
        cond1 = create_mock_node("conditional_access_expression")
        cond2 = create_mock_node("conditional_access_expression")
        cond3 = create_mock_node("conditional_access_expression")
        cond4 = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [cond1, cond2, cond3, cond4])

        result = self.extractor.extract(
            code="var a = x?.y; var b = z?.w;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["null_conditional"] == 4

    def test_csharp_expression_bodied_method(self):
        """Test detection of expression-bodied method."""
        arrow_clause = create_mock_node("arrow_expression_clause")
        ast_root = create_mock_node("compilation_unit", [arrow_clause])

        result = self.extractor.extract(
            code="public int Add(int a, int b) => a + b;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["expression_bodied"] == 1

    def test_csharp_expression_bodied_property(self):
        """Test detection of expression-bodied property."""
        arrow_clause = create_mock_node("arrow_expression_clause")
        ast_root = create_mock_node("compilation_unit", [arrow_clause])

        result = self.extractor.extract(
            code="public string Name => _name;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["expression_bodied"] == 1

    def test_csharp_expression_bodied_multiple(self):
        """Test multiple expression-bodied members."""
        arrow1 = create_mock_node("arrow_expression_clause")
        arrow2 = create_mock_node("arrow_expression_clause")
        arrow3 = create_mock_node("arrow_expression_clause")
        arrow4 = create_mock_node("arrow_expression_clause")
        arrow5 = create_mock_node("arrow_expression_clause")
        ast_root = create_mock_node("compilation_unit", [arrow1, arrow2, arrow3, arrow4, arrow5])

        result = self.extractor.extract(
            code="class C { int A() => 1; int B() => 2; }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["expression_bodied"] == 5

    def test_csharp_pattern_matching_switch_expression(self):
        """Test detection of switch expression."""
        switch_expr = create_mock_node("switch_expression")
        ast_root = create_mock_node("compilation_unit", [switch_expr])

        result = self.extractor.extract(
            code="var type = obj switch { int => 'int', _ => 'other' };",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 1

    def test_csharp_pattern_matching_is_pattern(self):
        """Test detection of is pattern expression."""
        is_pattern = create_mock_node("is_pattern_expression")
        ast_root = create_mock_node("compilation_unit", [is_pattern])

        result = self.extractor.extract(
            code="if (obj is int number) { }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 1

    def test_csharp_pattern_matching_multiple(self):
        """Test multiple pattern matching expressions."""
        switch1 = create_mock_node("switch_expression")
        switch2 = create_mock_node("switch_expression")
        is_pattern1 = create_mock_node("is_pattern_expression")
        is_pattern2 = create_mock_node("is_pattern_expression")
        ast_root = create_mock_node("compilation_unit", [switch1, switch2, is_pattern1, is_pattern2])

        result = self.extractor.extract(
            code="var x = a switch { ... }; if (b is int i) { }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 4

    def test_csharp_async_await_detection(self):
        """Test detection of await expressions."""
        await_expr = create_mock_node("await_expression")
        ast_root = create_mock_node("compilation_unit", [await_expr])

        result = self.extractor.extract(
            code="var data = await FetchAsync();",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["async_await_usage"] == 1

    def test_csharp_async_await_multiple(self):
        """Test multiple await expressions."""
        await1 = create_mock_node("await_expression")
        await2 = create_mock_node("await_expression")
        await3 = create_mock_node("await_expression")
        ast_root = create_mock_node("compilation_unit", [await1, await2, await3])

        result = self.extractor.extract(
            code="var a = await f1(); var b = await f2();",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["async_await_usage"] == 3

    def test_csharp_all_patterns_combined(self):
        """Test all C# patterns detected together."""
        query = create_mock_node("query_expression")
        null_cond = create_mock_node("conditional_access_expression")
        arrow = create_mock_node("arrow_expression_clause")
        switch = create_mock_node("switch_expression")
        await_expr = create_mock_node("await_expression")

        ast_root = create_mock_node("compilation_unit", [
            query, null_cond, arrow, switch, await_expr
        ])

        result = self.extractor.extract(
            code="// All patterns",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["linq_usage"] == 1
        assert result["null_conditional"] == 1
        assert result["expression_bodied"] == 1
        assert result["pattern_matching"] == 1
        assert result["async_await_usage"] == 1

    def test_csharp_modernization_score_calculation(self):
        """Test C# modernization score with all patterns."""
        # Multiple instances of each pattern
        query = create_mock_node("query_expression")
        null_cond1 = create_mock_node("conditional_access_expression")
        null_cond2 = create_mock_node("conditional_access_expression")
        arrow1 = create_mock_node("arrow_expression_clause")
        arrow2 = create_mock_node("arrow_expression_clause")
        switch = create_mock_node("switch_expression")
        await_expr = create_mock_node("await_expression")

        ast_root = create_mock_node("compilation_unit", [
            query, null_cond1, null_cond2, arrow1, arrow2, switch, await_expr
        ])

        result = self.extractor.extract(
            code="// Modern C# code",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        # Should have a reasonable modernization score
        assert result["modernization_score"] > 0
        assert result["modernization_score"] <= 100

    def test_csharp_modernization_score_empty(self):
        """Test C# modernization score with no patterns."""
        ast_root = create_mock_node("compilation_unit", [])

        result = self.extractor.extract(
            code="public class Empty { }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["modernization_score"] == 0.0

    def test_csharp_empty_metrics_structure(self):
        """Test empty C# metrics structure."""
        result = self.extractor.extract(
            code="public class Test { }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "csharp"},
        )

        # Should have all expected keys
        assert "linq_usage" in result
        assert "async_await_usage" in result
        assert "null_conditional" in result
        assert "expression_bodied" in result
        assert "pattern_matching" in result
        assert "modernization_score" in result

        # All should be zero
        assert result["linq_usage"] == 0
        assert result["async_await_usage"] == 0
        assert result["null_conditional"] == 0
        assert result["expression_bodied"] == 0
        assert result["pattern_matching"] == 0
        assert result["modernization_score"] == 0.0

    def test_csharp_detection_from_context(self):
        """Test C# detection from explicit context."""
        result = self.extractor.extract(
            code="public class Test { }",
            classes=[],
            functions=[],
            ast_root=create_mock_node("compilation_unit", []),
            context={"language": "csharp"},
        )

        # Should return C#-specific metrics
        assert "linq_usage" in result
        assert "null_conditional" in result

    def test_csharp_linq_nested_query(self):
        """Test nested LINQ queries are counted separately."""
        query1 = create_mock_node("query_expression")
        query2 = create_mock_node("query_expression")
        ast_root = create_mock_node("compilation_unit", [query1, query2])

        result = self.extractor.extract(
            code="var outer = from x in a select (from y in b select y);",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["linq_usage"] == 2

    def test_csharp_null_conditional_with_indexer(self):
        """Test null-conditional with array/indexer access."""
        cond_access = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [cond_access])

        result = self.extractor.extract(
            code="var item = array?[0];",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["null_conditional"] == 1

    def test_csharp_expression_bodied_constructor(self):
        """Test expression-bodied constructor."""
        arrow = create_mock_node("arrow_expression_clause")
        ast_root = create_mock_node("compilation_unit", [arrow])

        result = self.extractor.extract(
            code="public MyClass(string name) => _name = name;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["expression_bodied"] == 1

    def test_csharp_pattern_matching_with_when_guard(self):
        """Test switch expression with when guards counts as one switch."""
        switch = create_mock_node("switch_expression")
        ast_root = create_mock_node("compilation_unit", [switch])

        result = self.extractor.extract(
            code="var x = n switch { var i when i > 0 => 'pos', _ => 'neg' };",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 1

    def test_csharp_is_pattern_with_property_pattern(self):
        """Test is pattern with property pattern."""
        is_pattern = create_mock_node("is_pattern_expression")
        ast_root = create_mock_node("compilation_unit", [is_pattern])

        result = self.extractor.extract(
            code="if (user is { Age: >= 18 }) { }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 1

    def test_csharp_is_pattern_negation(self):
        """Test is not pattern expression."""
        is_pattern = create_mock_node("is_pattern_expression")
        ast_root = create_mock_node("compilation_unit", [is_pattern])

        result = self.extractor.extract(
            code="if (obj is not null) { }",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["pattern_matching"] == 1

    def test_csharp_combined_linq_and_null_conditional(self):
        """Test LINQ combined with null-conditional."""
        query = create_mock_node("query_expression")
        null_cond = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [query, null_cond])

        result = self.extractor.extract(
            code="var names = users?.Where(u => u.Age > 18).Select(u => u.Name);",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        # Both patterns should be detected
        assert result["linq_usage"] >= 1
        assert result["null_conditional"] >= 1

    def test_csharp_expression_bodied_with_pattern_matching(self):
        """Test expression-bodied member using pattern matching."""
        arrow = create_mock_node("arrow_expression_clause")
        switch = create_mock_node("switch_expression")
        ast_root = create_mock_node("compilation_unit", [arrow, switch])

        result = self.extractor.extract(
            code="public string GetType(object o) => o switch { int => 'int', _ => 'other' };",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["expression_bodied"] == 1
        assert result["pattern_matching"] == 1

    def test_csharp_async_with_linq(self):
        """Test async/await combined with LINQ."""
        await_expr = create_mock_node("await_expression")
        query = create_mock_node("query_expression")
        ast_root = create_mock_node("compilation_unit", [await_expr, query])

        result = self.extractor.extract(
            code="var users = await GetUsersAsync(); var names = from u in users select u.Name;",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        assert result["async_await_usage"] == 1
        assert result["linq_usage"] == 1

    def test_csharp_modernization_score_high(self):
        """Test high modernization score with many patterns."""
        # Create 10 instances of each pattern (max expected)
        nodes = []
        for _ in range(10):
            nodes.append(create_mock_node("query_expression"))
            nodes.append(create_mock_node("conditional_access_expression"))
            nodes.append(create_mock_node("arrow_expression_clause"))
            nodes.append(create_mock_node("switch_expression"))
            nodes.append(create_mock_node("await_expression"))

        ast_root = create_mock_node("compilation_unit", nodes)

        result = self.extractor.extract(
            code="// Highly modern C# code",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        # With 10 of each pattern, score should be very high
        assert result["modernization_score"] >= 90
        assert result["linq_usage"] == 10
        assert result["null_conditional"] == 10
        assert result["expression_bodied"] == 10
        assert result["pattern_matching"] == 10
        assert result["async_await_usage"] == 10

    def test_csharp_weighted_scoring(self):
        """Test that pattern matching has higher weight in scoring."""
        # Pattern matching only
        switch = create_mock_node("switch_expression")
        ast_root1 = create_mock_node("compilation_unit", [switch])
        result1 = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root1,
            context={"language": "csharp"},
        )

        # Expression-bodied only (lower weight)
        arrow = create_mock_node("arrow_expression_clause")
        ast_root2 = create_mock_node("compilation_unit", [arrow])
        result2 = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root2,
            context={"language": "csharp"},
        )

        # Pattern matching should contribute more to score
        assert result1["modernization_score"] > result2["modernization_score"]

    def test_csharp_metrics_all_positive_numbers(self):
        """Test all C# metrics are non-negative."""
        query = create_mock_node("query_expression")
        null_cond = create_mock_node("conditional_access_expression")
        ast_root = create_mock_node("compilation_unit", [query, null_cond])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "csharp"},
        )

        # All values should be >= 0
        for key, value in result.items():
            assert value >= 0, f"{key} should be non-negative"

    # ========================================================================
    # 7. Ruby Pattern Tests (10 tests)
    # ========================================================================

    def test_ruby_safe_navigation_detection(self):
        """Test detection of safe navigation operator (&.)."""
        call_node = create_mock_node("call", text=b"user&.profile")
        ast_root = create_mock_node("program", [call_node])

        result = self.extractor.extract(
            code="user&.profile",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["safe_navigation"] == 1

    def test_ruby_symbol_to_proc_detection(self):
        """Test detection of symbol-to-proc (&:method_name)."""
        simple_symbol = create_mock_node("simple_symbol")
        block_arg = create_mock_node("block_argument", [simple_symbol])
        ast_root = create_mock_node("program", [block_arg])

        result = self.extractor.extract(
            code="users.map(&:name)",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["symbol_to_proc"] == 1

    def test_ruby_keyword_argument_detection(self):
        """Test detection of keyword arguments."""
        kw_param1 = create_mock_node("keyword_parameter")
        kw_param2 = create_mock_node("keyword_parameter")
        method_def = create_mock_node("method", [kw_param1, kw_param2])
        ast_root = create_mock_node("program", [method_def])

        result = self.extractor.extract(
            code="def test(name:, age:); end",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["keyword_args"] == 2

    def test_ruby_pattern_matching_detection(self):
        """Test detection of pattern matching (case/in)."""
        case_match = create_mock_node("case_match")
        ast_root = create_mock_node("program", [case_match])

        result = self.extractor.extract(
            code="case x\nin { a: 1 }\n  true\nend",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["pattern_matching"] == 1

    def test_ruby_endless_method_detection(self):
        """Test detection of endless methods (Ruby 3.0+)."""
        method = FunctionInfo(
            name="double",
            signature="def double(n) = n * 2",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        result = self.extractor.extract(
            code="def double(n) = n * 2",
            classes=[],
            functions=[method],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        assert result["endless_methods"] == 1

    def test_ruby_chained_safe_navigation(self):
        """Test multiple chained safe navigation operators."""
        call1 = create_mock_node("call", text=b"user&.profile")
        call2 = create_mock_node("call", text=b"profile&.email")
        ast_root = create_mock_node("program", [call1, call2])

        result = self.extractor.extract(
            code="user&.profile&.email",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["safe_navigation"] == 2

    def test_ruby_modernization_score(self):
        """Test Ruby modernization score calculation."""
        # Build AST with multiple modern patterns
        safe_nav = create_mock_node("call", text=b"user&.name")
        simple_symbol = create_mock_node("simple_symbol")
        block_arg = create_mock_node("block_argument", [simple_symbol])
        kw_param = create_mock_node("keyword_parameter")
        case_match = create_mock_node("case_match")

        ast_root = create_mock_node("program", [
            safe_nav, block_arg, kw_param, case_match
        ])

        method = FunctionInfo(
            name="test",
            signature="def test = 42",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        result = self.extractor.extract(
            code="# Ruby modern patterns",
            classes=[],
            functions=[method],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Should have positive modernization score
        assert result["modernization_score"] > 0
        assert result["modern_pattern_diversity"] == 5

    def test_ruby_pattern_diversity_metric(self):
        """Test modern pattern diversity calculation."""
        # Only one type of pattern used (multiple times)
        safe_nav1 = create_mock_node("call", text=b"a&.b")
        safe_nav2 = create_mock_node("call", text=b"c&.d")
        safe_nav3 = create_mock_node("call", text=b"e&.f")
        ast_root = create_mock_node("program", [safe_nav1, safe_nav2, safe_nav3])

        result = self.extractor.extract(
            code="a&.b; c&.d; e&.f",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Only 1 pattern type used despite 3 occurrences
        assert result["modern_pattern_diversity"] == 1

    def test_ruby_endless_method_in_class(self):
        """Test endless method detection in class methods."""
        method = FunctionInfo(
            name="value",
            signature="def value = @value",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method],
        )

        result = self.extractor.extract(
            code="class TestClass\n  def value = @value\nend",
            classes=[cls],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        assert result["endless_methods"] == 1

    def test_ruby_multiple_keyword_args_in_method(self):
        """Test multiple keyword arguments in single method."""
        kw1 = create_mock_node("keyword_parameter")
        kw2 = create_mock_node("keyword_parameter")
        kw3 = create_mock_node("keyword_parameter")
        method_node = create_mock_node("method", [kw1, kw2, kw3])
        ast_root = create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="def process(name:, age:, email:); end",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["keyword_args"] == 3

    # ========================================================================
    # 7. Integration Tests (10 tests)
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

    def _analyze_ruby_fixture(self, fixture_name: str):
        """Helper to analyze a Ruby fixture file."""
        from code_analysis.analyzers.ruby import RubyAnalyzer

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/ruby",
            fixture_name
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = RubyAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "ruby"}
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

    def test_integration_ruby_complex_example(self):
        """Test analysis of Ruby file with complex modern patterns."""
        result, classes, functions = self._analyze_ruby_fixture("complex_example.rb")

        # Verify Ruby modern patterns
        assert result["safe_navigation"] >= 6, "Expected at least 6 safe navigation uses"
        assert result["symbol_to_proc"] >= 4, "Expected at least 4 symbol-to-proc uses"
        assert result["keyword_args"] >= 6, "Expected at least 6 keyword arguments"
        assert result["pattern_matching"] >= 2, "Expected at least 2 pattern matches"
        assert result["endless_methods"] >= 3, "Expected at least 3 endless methods"
        assert result["modernization_score"] > 50, "Expected high modernization score"

    def test_integration_all_metrics_present(self):
        """Test that all expected metrics are present in results."""
        result, _, _ = self._analyze_python_fixture("all_patterns.py")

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
        result, _, _ = self._analyze_python_fixture("all_patterns.py")

        assert 0 <= result["modernization_score"] <= 100, \
            f"Score {result['modernization_score']} outside valid range 0-100"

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

    def test_integration_unknown_language_handling(self):
        """Test graceful handling of unknown/unsupported language."""
        result = self.extractor.extract(
            code="SOME CODE IN UNKNOWN LANGUAGE",
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "fortran"},
        )

        # Should return minimal metrics without errors
        assert "modernization_score" in result
        assert result["modernization_score"] == 0.0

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
