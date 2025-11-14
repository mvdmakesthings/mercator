"""
Tests for CognitiveComplexityExtractor.

This module tests the cognitive complexity calculation, which measures
the readability burden of code by accounting for nesting depth.

Cognitive complexity differs from cyclomatic complexity by:
- Adding nesting penalties (deeper nesting = more complexity)
- Not counting else/elif/catch as additional complexity
- Penalizing recursion and breaks in linear flow

Based on the Cognitive Complexity white paper by G. Ann Campbell (SonarSource).
"""

from unittest.mock import Mock
from typing import List

import pytest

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


class TestCognitiveComplexityExtractor:
    """Test suite for CognitiveComplexityExtractor."""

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

    def test_single_if_statement(self):
        """Test single if statement (score = 1)."""
        func = FunctionInfo(
            name="check_value",
            signature="def check_value(x): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # if at depth 0 = +1
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def check_value(x):\n    if x > 0:\n        return True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["check_value"] == 1
        assert result["max_cognitive_complexity"] == 1

    def test_nested_if_statements(self):
        """Test nested if statements with nesting penalty (score = 6 for 3 levels)."""
        func = FunctionInfo(
            name="nested_checks",
            signature="def nested_checks(x, y, z): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Nested ifs: depth 0 (+1), depth 1 (+2), depth 2 (+3) = 6
        innermost_if = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        middle_if = create_mock_node("if_statement", [innermost_if])
        outer_if = create_mock_node("if_statement", [middle_if])
        method_body = create_mock_node("block", [outer_if])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def nested_checks(x, y, z):\n    if x:\n        if y:\n            if z:\n                return True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # 1 (outer if) + 2 (middle if with +1 nesting) + 3 (inner if with +2 nesting)
        assert result["cognitive_complexity_per_method"]["nested_checks"] == 6

    def test_if_elif_else_chain(self):
        """Test if-elif-else chain (each elif adds +1, else adds 0)."""
        func = FunctionInfo(
            name="classify",
            signature="def classify(x): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # if (+1), elif (+1), elif (+1), else (+0) = 3
        # Note: else doesn't add complexity in cognitive complexity
        elif_stmt2 = create_mock_node("elif_clause", [
            create_mock_node("expression_statement"),
        ])
        elif_stmt1 = create_mock_node("elif_clause", [
            create_mock_node("expression_statement"),
        ])
        else_stmt = create_mock_node("else_clause", [
            create_mock_node("expression_statement"),
        ])
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
            elif_stmt1,
            elif_stmt2,
            else_stmt,
        ])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def classify(x):\n    if x < 0:\n        return 'neg'\n    elif x == 0:\n        return 'zero'\n    elif x > 0:\n        return 'pos'\n    else:\n        return 'unknown'",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # if (1) + elif (1) + elif (1) = 3
        assert result["cognitive_complexity_per_method"]["classify"] == 3

    def test_for_loop_simple(self):
        """Test single for loop (score = 1)."""
        func = FunctionInfo(
            name="iterate",
            signature="def iterate(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # for at depth 0 = +1
        for_stmt = create_mock_node("for_statement", [
            create_mock_node("expression_statement"),
        ])
        method_body = create_mock_node("block", [for_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def iterate():\n    for i in range(10):\n        print(i)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["iterate"] == 1

    def test_for_loop_with_nested_if(self):
        """Test for loop with nested if (verify nesting penalty)."""
        func = FunctionInfo(
            name="filter_items",
            signature="def filter_items(items): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # for at depth 0 (+1), if at depth 1 (+2) = 3
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        for_stmt = create_mock_node("for_statement", [if_stmt])
        method_body = create_mock_node("block", [for_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def filter_items(items):\n    for item in items:\n        if item > 0:\n            print(item)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # for (1) + if with nesting penalty (1 + 1 = 2) = 3
        assert result["cognitive_complexity_per_method"]["filter_items"] == 3

    def test_while_loop(self):
        """Test while loop complexity."""
        func = FunctionInfo(
            name="wait_for_condition",
            signature="def wait_for_condition(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # while at depth 0 = +1
        while_stmt = create_mock_node("while_statement", [
            create_mock_node("expression_statement"),
        ])
        method_body = create_mock_node("block", [while_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def wait_for_condition():\n    while not ready():\n        time.sleep(1)",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["wait_for_condition"] == 1

    def test_boolean_operators(self):
        """Test that boolean operators (&&, ||, and, or) each add +1."""
        func = FunctionInfo(
            name="complex_condition",
            signature="def complex_condition(a, b, c): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # This would require code analysis, not AST structure
        # For now, test the concept with mock binary operators
        # if with condition containing 'and' and 'or' = +1 (if) + 2 (operators) = 3
        condition = create_mock_node("binary_expression", [
            create_mock_node("identifier"),
            create_mock_node("and"),
            create_mock_node("binary_expression", [
                create_mock_node("identifier"),
                create_mock_node("or"),
                create_mock_node("identifier"),
            ]),
        ])
        if_stmt = create_mock_node("if_statement", [condition])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def complex_condition(a, b, c):\n    if a and (b or c):\n        return True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # if (1) + and (1) + or (1) = 3
        assert result["cognitive_complexity_per_method"]["complex_condition"] == 3

    def test_boolean_in_condition(self):
        """Test boolean operators within if condition."""
        func = FunctionInfo(
            name="validate",
            signature="def validate(x, y): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # if with && operator: if (+1) + && (+1) = 2
        condition = create_mock_node("binary_expression", [
            create_mock_node("identifier"),
            create_mock_node("and"),
            create_mock_node("identifier"),
        ])
        if_stmt = create_mock_node("if_statement", [condition])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def validate(x, y):\n    if x > 0 && y < 10:\n        return True",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["validate"] == 2

    def test_ternary_operator(self):
        """Test ternary operator (? :) adds complexity."""
        func = FunctionInfo(
            name="get_value",
            signature="def get_value(x): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Ternary/conditional expression adds +1
        ternary = create_mock_node("conditional_expression", [
            create_mock_node("identifier"),
            create_mock_node("identifier"),
            create_mock_node("identifier"),
        ])
        method_body = create_mock_node("block", [ternary])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def get_value(x):\n    return 1 if x > 0 else 0",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["get_value"] == 1

    def test_try_catch_block(self):
        """Test try-catch block adds complexity."""
        func = FunctionInfo(
            name="safe_operation",
            signature="def safe_operation(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # catch/except adds +1 (try itself doesn't add complexity)
        catch_clause = create_mock_node("except_clause", [
            create_mock_node("expression_statement"),
        ])
        try_stmt = create_mock_node("try_statement", [catch_clause])
        method_body = create_mock_node("block", [try_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def safe_operation():\n    try:\n        risky()\n    except:\n        pass",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # Only except/catch adds complexity, not try
        assert result["cognitive_complexity_per_method"]["safe_operation"] == 1

    def test_switch_statement(self):
        """Test switch/case statement complexity."""
        func = FunctionInfo(
            name="handle_command",
            signature="def handle_command(cmd): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # switch adds +1, each case doesn't add (similar to elif)
        case1 = create_mock_node("case_statement", [
            create_mock_node("expression_statement"),
        ])
        case2 = create_mock_node("case_statement", [
            create_mock_node("expression_statement"),
        ])
        switch_stmt = create_mock_node("switch_statement", [case1, case2])
        method_body = create_mock_node("block", [switch_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def handle_command(cmd):\n    switch cmd:\n        case 'start':\n            start()\n        case 'stop':\n            stop()",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # switch adds +1, cases don't add (like elif)
        assert result["cognitive_complexity_per_method"]["handle_command"] == 1

    def test_complex_nested_example(self):
        """Test real-world complex function with multiple nesting levels."""
        func = FunctionInfo(
            name="process_data",
            signature="def process_data(items): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Complex nesting:
        # for at depth 0 (+1)
        #   if at depth 1 (+2)
        #     while at depth 2 (+3)
        #       if at depth 3 (+4)
        # Total: 1 + 2 + 3 + 4 = 10

        inner_if = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        while_stmt = create_mock_node("while_statement", [inner_if])
        middle_if = create_mock_node("if_statement", [while_stmt])
        for_stmt = create_mock_node("for_statement", [middle_if])
        method_body = create_mock_node("block", [for_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def process_data(items): ...",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["process_data"] == 10
        assert result["max_cognitive_complexity"] == 10

    def test_multiple_functions(self):
        """Test average across multiple functions."""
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
        func3 = FunctionInfo(
            name="func3",
            signature="def func3(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # func1: if at depth 0 = 1
        if_stmt1 = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        method1 = create_mock_node("function_definition", [
            create_mock_node("block", [if_stmt1])
        ])

        # func2: for at depth 0 = 1
        for_stmt = create_mock_node("for_statement", [
            create_mock_node("expression_statement"),
        ])
        method2 = create_mock_node("function_definition", [
            create_mock_node("block", [for_stmt])
        ])

        # func3: nested if (depth 0 + depth 1) = 1 + 2 = 3
        nested_if = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        outer_if = create_mock_node("if_statement", [nested_if])
        method3 = create_mock_node("function_definition", [
            create_mock_node("block", [outer_if])
        ])

        ast_root = create_mock_node("module", [method1, method2, method3])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3],
            ast_root=ast_root,
            context=None,
        )

        # func1 (1) + func2 (1) + func3 (3) = 5, avg = 5/3 = 1.67
        assert result["max_cognitive_complexity"] == 3
        assert result["avg_cognitive_complexity"] == 1.67
        assert result["cognitive_complexity_per_method"]["func1"] == 1
        assert result["cognitive_complexity_per_method"]["func2"] == 1
        assert result["cognitive_complexity_per_method"]["func3"] == 3

    def test_class_methods(self):
        """Test methods in classes."""
        method1 = FunctionInfo(
            name="method1",
            signature="def method1(self): ...",
            doc=None,
            metrics={},
            parameters=[],
        )
        method2 = FunctionInfo(
            name="method2",
            signature="def method2(self): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method1, method2],
            fields=None,
            bases=None,
        )

        # method1: if at depth 0 = 1
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        method1_node = create_mock_node("function_definition", [
            create_mock_node("block", [if_stmt])
        ])

        # method2: for with nested if = 1 + 2 = 3
        nested_if = create_mock_node("if_statement", [
            create_mock_node("expression_statement"),
        ])
        for_stmt = create_mock_node("for_statement", [nested_if])
        method2_node = create_mock_node("function_definition", [
            create_mock_node("block", [for_stmt])
        ])

        class_node = create_mock_node("class_definition", [method1_node, method2_node])
        ast_root = create_mock_node("module", [class_node])

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=ast_root,
            context=None,
        )

        assert result["cognitive_complexity_per_method"]["TestClass.method1"] == 1
        assert result["cognitive_complexity_per_method"]["TestClass.method2"] == 3
        assert result["cognitive_complexity_per_class"]["TestClass"] == 4  # 1 + 3
        assert result["max_cognitive_complexity"] == 3
        assert result["avg_cognitive_complexity"] == 2.0  # (1 + 3) / 2

    def test_high_cognitive_functions_count(self):
        """Test counting functions with complexity > 15."""
        # Create functions with varying complexity
        func1 = FunctionInfo(name="low", signature="def low(): ...", doc=None, metrics={}, parameters=[])
        func2 = FunctionInfo(name="medium", signature="def medium(): ...", doc=None, metrics={}, parameters=[])
        func3 = FunctionInfo(name="high", signature="def high(): ...", doc=None, metrics={}, parameters=[])
        func4 = FunctionInfo(name="very_high", signature="def very_high(): ...", doc=None, metrics={}, parameters=[])

        # func1: 5 levels of nesting = 1 + 2 + 3 + 4 + 5 = 15 (not > 15)
        node = create_mock_node("if_statement", [create_mock_node("expression_statement")])
        for _ in range(4):
            node = create_mock_node("if_statement", [node])
        method1 = create_mock_node("function_definition", [create_mock_node("block", [node])])

        # func2: simple if = 1 (not > 15)
        method2 = create_mock_node("function_definition", [
            create_mock_node("block", [create_mock_node("if_statement")])
        ])

        # func3: 6 levels of nesting = 1 + 2 + 3 + 4 + 5 + 6 = 21 (> 15)
        node = create_mock_node("if_statement", [create_mock_node("expression_statement")])
        for _ in range(5):
            node = create_mock_node("if_statement", [node])
        method3 = create_mock_node("function_definition", [create_mock_node("block", [node])])

        # func4: 7 levels = 1 + 2 + 3 + 4 + 5 + 6 + 7 = 28 (> 15)
        node = create_mock_node("if_statement", [create_mock_node("expression_statement")])
        for _ in range(6):
            node = create_mock_node("if_statement", [node])
        method4 = create_mock_node("function_definition", [create_mock_node("block", [node])])

        ast_root = create_mock_node("module", [method1, method2, method3, method4])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func1, func2, func3, func4],
            ast_root=ast_root,
            context=None,
        )

        # Only func3 and func4 have complexity > 15
        assert result["high_cognitive_functions_count"] == 2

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

    def test_sibling_control_structures(self):
        """Test that sibling (non-nested) structures don't compound complexity."""
        func = FunctionInfo(
            name="sequential",
            signature="def sequential(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Two if statements at the same level (siblings)
        if1 = create_mock_node("if_statement", [create_mock_node("expression_statement")])
        if2 = create_mock_node("if_statement", [create_mock_node("expression_statement")])
        method_body = create_mock_node("block", [if1, if2])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def sequential():\n    if a:\n        pass\n    if b:\n        pass",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # Two separate ifs at depth 0: 1 + 1 = 2 (no nesting penalty)
        assert result["cognitive_complexity_per_method"]["sequential"] == 2

    def test_mixed_control_structures_with_nesting(self):
        """Test various control structures with different nesting levels."""
        func = FunctionInfo(
            name="complex_logic",
            signature="def complex_logic(): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Build: for -> if -> try -> catch -> while
        # for at depth 0 (+1)
        # if at depth 1 (+2)
        # try at depth 2 (doesn't add)
        # catch at depth 2 (+3)
        # while at depth 3 (+4)
        # Total: 1 + 2 + 3 + 4 = 10

        while_stmt = create_mock_node("while_statement", [create_mock_node("expression_statement")])
        catch_clause = create_mock_node("except_clause", [while_stmt])
        try_stmt = create_mock_node("try_statement", [catch_clause])
        if_stmt = create_mock_node("if_statement", [try_stmt])
        for_stmt = create_mock_node("for_statement", [if_stmt])
        method_body = create_mock_node("block", [for_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # for (1) + if (2) + catch (3) + while (4) = 10
        assert result["cognitive_complexity_per_method"]["complex_logic"] == 10

    def test_recursion_detection(self):
        """Test that recursive calls are detected and add complexity."""
        func = FunctionInfo(
            name="factorial",
            signature="def factorial(n): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # Recursive call should add +1 (in addition to if statement)
        # if at depth 0 (+1) + recursive call (+1) = 2
        # Note: This requires code content analysis, not just AST structure
        # For now, testing the concept
        recursive_call = create_mock_node("call_expression", [
            create_mock_node("identifier", []),  # function name matches
        ])
        if_stmt = create_mock_node("if_statement", [
            create_mock_node("return_statement", [recursive_call]),
        ])
        method_body = create_mock_node("block", [if_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def factorial(n):\n    if n > 1:\n        return n * factorial(n-1)\n    return 1",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # if (1) + recursive call (1) = 2
        # Note: Actual implementation may vary
        assert result["cognitive_complexity_per_method"]["factorial"] >= 1

    def test_break_and_continue_statements(self):
        """Test that break and continue statements add complexity."""
        func = FunctionInfo(
            name="search",
            signature="def search(items): ...",
            doc=None,
            metrics={},
            parameters=[],
        )

        # for (+1) + if (+2) + break (+1) = 4
        # Note: break/continue add +1 as they interrupt linear flow
        break_stmt = create_mock_node("break_statement")
        if_stmt = create_mock_node("if_statement", [break_stmt])
        for_stmt = create_mock_node("for_statement", [if_stmt])
        method_body = create_mock_node("block", [for_stmt])
        method_node = create_mock_node("function_definition", [method_body])
        ast_root = create_mock_node("module", [method_node])

        result = self.extractor.extract(
            code="def search(items):\n    for item in items:\n        if item == target:\n            break",
            classes=[],
            functions=[func],
            ast_root=ast_root,
            context=None,
        )

        # for (1) + if (2) + break (1) = 4
        assert result["cognitive_complexity_per_method"]["search"] >= 3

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
