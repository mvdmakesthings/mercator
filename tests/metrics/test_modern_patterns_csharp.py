"""
Tests for ModernPatternsExtractor - C# patterns.

This module tests C# modern pattern detection:
- LINQ query expressions
- Null-conditional operator (?.)
- Expression-bodied members (=> syntax)
- Pattern matching (switch expressions, is patterns)
- Async/await
"""

from typing import List
from unittest.mock import Mock

from code_analysis.models import FunctionInfo


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "query_expression", "switch_expression")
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


class TestModernPatternsCSharp:
    """Test suite for C# modern pattern detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # C# Pattern Tests (35 unit tests)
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

    def test_csharp_detection_from_signature(self):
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
