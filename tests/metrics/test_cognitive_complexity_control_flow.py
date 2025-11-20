"""
Tests for CognitiveComplexityExtractor - Control Flow Structures.

This module tests cognitive complexity calculation for various control flow
structures including if/elif/else, loops, and nested structures.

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


class TestCognitiveComplexityControlFlow:
    """Test suite for control flow cognitive complexity calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.cognitive import CognitiveComplexityExtractor
        self.extractor = CognitiveComplexityExtractor()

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
