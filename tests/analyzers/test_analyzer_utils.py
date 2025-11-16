"""
Comprehensive tests for code_analysis/analyzers/utils.py.

This module tests all utility classes used by language analyzers:
- NodeTypeMatcher: AST node type checking
- TreeWalker: Tree traversal utilities
- ModifierExtractor: Modifier/attribute extraction
- FieldExtractor: Instance field extraction
- ClassInfoBuilder: Class extraction builder pattern
"""

import re
from unittest.mock import MagicMock, Mock
import pytest

from code_analysis.analyzers.utils import (
    NodeTypeMatcher,
    TreeWalker,
    ModifierExtractor,
    FieldExtractor,
    ClassInfoBuilder,
    ClassExtractionConfig,
)
from code_analysis.models import ClassInfo, FieldInfo, FunctionInfo, MethodParameter


# ============================================================================
# Mock Node Helpers
# ============================================================================

def create_mock_node(node_type: str, text: str = "", children=None):
    """Create a mock AST node with type, text, and optional children."""
    node = Mock()
    node.type = node_type
    node.text = text
    node.children = children or []
    node.start_byte = 0
    node.end_byte = len(text)
    node.start_point = (0, 0)
    node.end_point = (0, len(text))
    return node


# ============================================================================
# NodeTypeMatcher Tests
# ============================================================================

class TestNodeTypeMatcher:
    """Tests for NodeTypeMatcher utility class."""

    def test_is_type_matches(self):
        """Test is_type returns True for matching node type."""
        node = create_mock_node("class_definition", "class Foo")
        assert NodeTypeMatcher.is_type(node, "class_definition") is True

    def test_is_type_no_match(self):
        """Test is_type returns False for non-matching node type."""
        node = create_mock_node("function_definition", "def foo()")
        assert NodeTypeMatcher.is_type(node, "class_definition") is False

    def test_is_type_none_node(self):
        """Test is_type returns False for None node."""
        assert NodeTypeMatcher.is_type(None, "class_definition") is False

    def test_is_type_node_without_type_attribute(self):
        """Test is_type handles nodes without type attribute gracefully."""
        node = Mock(spec=[])  # No type attribute
        assert NodeTypeMatcher.is_type(node, "class_definition") is False

    def test_is_any_of_matches_first(self):
        """Test is_any_of matches first type in set."""
        node = create_mock_node("class_definition", "class Foo")
        types = {"class_definition", "struct_definition", "interface_definition"}
        assert NodeTypeMatcher.is_any_of(node, types) is True

    def test_is_any_of_matches_middle(self):
        """Test is_any_of matches middle type in set."""
        node = create_mock_node("struct_definition", "struct Bar")
        types = {"class_definition", "struct_definition", "interface_definition"}
        assert NodeTypeMatcher.is_any_of(node, types) is True

    def test_is_any_of_no_match(self):
        """Test is_any_of returns False when no types match."""
        node = create_mock_node("function_definition", "def foo()")
        types = {"class_definition", "struct_definition"}
        assert NodeTypeMatcher.is_any_of(node, types) is False

    def test_is_any_of_none_node(self):
        """Test is_any_of returns False for None node."""
        assert NodeTypeMatcher.is_any_of(None, {"class_definition"}) is False

    def test_is_any_of_empty_set(self):
        """Test is_any_of with empty type set."""
        node = create_mock_node("class_definition", "class Foo")
        assert NodeTypeMatcher.is_any_of(node, set()) is False

    def test_matches_pattern_simple_prefix(self):
        """Test matches_pattern with simple prefix pattern."""
        node = create_mock_node("method_declaration", "public void foo()")
        assert NodeTypeMatcher.matches_pattern(node, r"method_.*") is True

    def test_matches_pattern_suffix(self):
        """Test matches_pattern with suffix pattern."""
        node = create_mock_node("class_declaration", "class Foo")
        assert NodeTypeMatcher.matches_pattern(node, r".*_declaration") is True

    def test_matches_pattern_complex_regex(self):
        """Test matches_pattern with complex regex."""
        node = create_mock_node("async_function_definition", "async def foo()")
        # Match async_* or static_* patterns
        assert NodeTypeMatcher.matches_pattern(node, r"(async|static)_\w+") is True

    def test_matches_pattern_no_match(self):
        """Test matches_pattern returns False for non-matching pattern."""
        node = create_mock_node("class_definition", "class Foo")
        assert NodeTypeMatcher.matches_pattern(node, r"method_.*") is False

    def test_matches_pattern_none_node(self):
        """Test matches_pattern returns False for None node."""
        assert NodeTypeMatcher.matches_pattern(None, r"method_.*") is False

    def test_matches_pattern_node_without_type(self):
        """Test matches_pattern handles node without type attribute."""
        node = Mock(spec=[])
        assert NodeTypeMatcher.matches_pattern(node, r"method_.*") is False


# ============================================================================
# TreeWalker Tests
# ============================================================================

class TestTreeWalker:
    """Tests for TreeWalker utility class."""

    def test_walk_with_filter_simple_predicate(self):
        """Test walk_with_filter with simple predicate."""
        # Create a tree: root -> child1, child2
        child1 = create_mock_node("identifier", "foo")
        child2 = create_mock_node("identifier", "bar")
        root = create_mock_node("root", "root", [child1, child2])

        # Filter only identifier nodes
        predicate = lambda n: n.type == "identifier"
        results = list(TreeWalker.walk_with_filter(root, predicate))

        assert len(results) == 2
        assert child1 in results
        assert child2 in results

    def test_walk_with_filter_include_root_true(self):
        """Test walk_with_filter includes root when predicate matches."""
        root = create_mock_node("class_definition", "class Foo")
        child = create_mock_node("identifier", "Foo")
        root.children = [child]

        predicate = lambda n: n.type == "class_definition"
        results = list(TreeWalker.walk_with_filter(root, predicate, include_root=True))

        assert len(results) == 1
        assert root in results

    def test_walk_with_filter_include_root_false(self):
        """Test walk_with_filter excludes root when include_root=False."""
        root = create_mock_node("class_definition", "class Foo")
        child = create_mock_node("identifier", "Foo")
        root.children = [child]

        predicate = lambda n: n.type == "class_definition"
        results = list(TreeWalker.walk_with_filter(root, predicate, include_root=False))

        assert len(results) == 0

    def test_walk_with_filter_nested_structure(self):
        """Test walk_with_filter with deeply nested structure."""
        # Create tree: root -> child1 -> grandchild1, child2 -> grandchild2
        grandchild1 = create_mock_node("identifier", "a")
        grandchild2 = create_mock_node("identifier", "b")
        child1 = create_mock_node("block", "block1", [grandchild1])
        child2 = create_mock_node("block", "block2", [grandchild2])
        root = create_mock_node("root", "root", [child1, child2])

        # Find all identifier nodes
        predicate = lambda n: n.type == "identifier"
        results = list(TreeWalker.walk_with_filter(root, predicate))

        assert len(results) == 2
        assert grandchild1 in results
        assert grandchild2 in results

    def test_walk_with_filter_none_root(self):
        """Test walk_with_filter handles None root gracefully."""
        predicate = lambda n: n.type == "identifier"
        results = list(TreeWalker.walk_with_filter(None, predicate))
        assert len(results) == 0

    def test_walk_with_filter_node_without_children(self):
        """Test walk_with_filter handles nodes without children attribute."""
        node = Mock(spec=["type"])
        node.type = "leaf"
        predicate = lambda n: True
        results = list(TreeWalker.walk_with_filter(node, predicate))
        assert len(results) == 1  # Just the root node

    def test_find_nodes_by_type_single_type(self):
        """Test find_nodes_by_type finds nodes of specific type."""
        child1 = create_mock_node("method_declaration", "void foo()")
        child2 = create_mock_node("field_declaration", "int x")
        child3 = create_mock_node("method_declaration", "void bar()")
        root = create_mock_node("class_body", "body", [child1, child2, child3])

        results = TreeWalker.find_nodes_by_type(root, {"method_declaration"})

        assert len(results) == 2
        assert child1 in results
        assert child3 in results

    def test_find_nodes_by_type_multiple_types(self):
        """Test find_nodes_by_type with multiple types."""
        child1 = create_mock_node("class_definition", "class Foo")
        child2 = create_mock_node("interface_definition", "interface Bar")
        child3 = create_mock_node("function_definition", "def baz()")
        root = create_mock_node("root", "root", [child1, child2, child3])

        results = TreeWalker.find_nodes_by_type(
            root, {"class_definition", "interface_definition"}
        )

        assert len(results) == 2
        assert child1 in results
        assert child2 in results

    def test_find_nodes_by_type_none_root(self):
        """Test find_nodes_by_type handles None root."""
        results = TreeWalker.find_nodes_by_type(None, {"class_definition"})
        assert results == []

    def test_find_first_child_found(self):
        """Test find_first_child finds first matching child."""
        child1 = create_mock_node("identifier", "foo")
        child2 = create_mock_node("parameter_list", "params")
        child3 = create_mock_node("block", "body")
        parent = create_mock_node("function", "func", [child1, child2, child3])

        result = TreeWalker.find_first_child(parent, "parameter_list")

        assert result == child2

    def test_find_first_child_not_found(self):
        """Test find_first_child returns None when no match."""
        child1 = create_mock_node("identifier", "foo")
        child2 = create_mock_node("block", "body")
        parent = create_mock_node("function", "func", [child1, child2])

        result = TreeWalker.find_first_child(parent, "parameter_list")

        assert result is None

    def test_find_first_child_none_parent(self):
        """Test find_first_child handles None parent."""
        result = TreeWalker.find_first_child(None, "parameter_list")
        assert result is None

    def test_find_first_child_only_direct_children(self):
        """Test find_first_child only searches direct children, not descendants."""
        grandchild = create_mock_node("target_type", "target")
        child = create_mock_node("intermediate", "inter", [grandchild])
        parent = create_mock_node("root", "root", [child])

        result = TreeWalker.find_first_child(parent, "target_type")

        # Should not find grandchild, only direct children
        assert result is None


# ============================================================================
# ModifierExtractor Tests
# ============================================================================

class TestModifierExtractor:
    """Tests for ModifierExtractor utility class."""

    def test_extract_modifiers_boolean_modifiers(self):
        """Test extract_modifiers with boolean modifiers (is_static, is_abstract)."""
        # Create modifiers: public static
        mod1 = create_mock_node("modifier", "public")
        mod2 = create_mock_node("modifier", "static")
        node = create_mock_node("method", "method", [mod1, mod2])

        mapping = {
            "public": "access",
            "private": "access",
            "static": "is_static",
            "abstract": "is_abstract",
        }

        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(node, mapping, get_text_fn)

        assert result["access"] == "public"
        assert result["is_static"] is True
        assert result["is_abstract"] is False

    def test_extract_modifiers_string_modifiers(self):
        """Test extract_modifiers with string modifiers (access levels)."""
        mod1 = create_mock_node("modifier", "private")
        node = create_mock_node("field", "field", [mod1])

        mapping = {
            "public": "access",
            "private": "access",
            "protected": "access",
        }

        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(node, mapping, get_text_fn)

        assert result["access"] == "private"

    def test_extract_modifiers_multiple_boolean_flags(self):
        """Test extract_modifiers with multiple boolean flags."""
        mod1 = create_mock_node("modifier", "static")
        mod2 = create_mock_node("modifier", "abstract")
        mod3 = create_mock_node("modifier", "virtual")
        node = create_mock_node("method", "method", [mod1, mod2, mod3])

        mapping = {
            "static": "is_static",
            "abstract": "is_abstract",
            "virtual": "is_virtual",
            "final": "is_final",
        }

        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(node, mapping, get_text_fn)

        assert result["is_static"] is True
        assert result["is_abstract"] is True
        assert result["is_virtual"] is True
        assert result["is_final"] is False  # Not present

    def test_extract_modifiers_none_node(self):
        """Test extract_modifiers handles None node."""
        mapping = {"public": "access"}
        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(None, mapping, get_text_fn)

        assert result == {}

    def test_extract_modifiers_empty_mapping(self):
        """Test extract_modifiers with empty mapping."""
        mod = create_mock_node("modifier", "public")
        node = create_mock_node("method", "method", [mod])

        result = ModifierExtractor.extract_modifiers(node, {}, lambda n: n.text)

        assert result == {}

    def test_extract_modifiers_no_modifiers_in_node(self):
        """Test extract_modifiers when node has no modifier children."""
        child = create_mock_node("identifier", "foo")
        node = create_mock_node("method", "method", [child])

        mapping = {"public": "access", "static": "is_static"}
        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(node, mapping, get_text_fn)

        # When no modifiers found in node, boolean fields should have default False
        # Since "access" has multiple mappings (public), it's a string field, but
        # we actually have multiple modifiers mapping to it (public only in this case)
        # Let me use single-modifier boolean flags instead
        assert result["is_static"] is False
        # Since "public" is the only modifier mapping to "access", it's detected as boolean
        # and gets False as default
        assert "access" in result
        assert result["access"] is False

    def test_extract_modifiers_unrecognized_modifier(self):
        """Test extract_modifiers ignores unrecognized modifiers."""
        mod1 = create_mock_node("modifier", "public")
        mod2 = create_mock_node("modifier", "unknown_modifier")
        node = create_mock_node("method", "method", [mod1, mod2])

        mapping = {"public": "access", "private": "access"}
        get_text_fn = lambda n: n.text

        result = ModifierExtractor.extract_modifiers(node, mapping, get_text_fn)

        assert result["access"] == "public"
        # unknown_modifier should be ignored


# ============================================================================
# FieldExtractor Tests
# ============================================================================

class TestFieldExtractor:
    """Tests for FieldExtractor utility class."""

    def test_extract_instance_fields_python_style(self):
        """Test extract_instance_fields with Python self. prefix."""
        # Create constructor with: self.name = name; self.age = age
        code = "self.name = name\nself.age = age"
        assignment1 = create_mock_node("assignment", "self.name = name")
        assignment2 = create_mock_node("assignment", "self.age = age")
        body = create_mock_node("block", code, [assignment1, assignment2])
        constructor = create_mock_node("function", "init", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=constructor,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert len(fields) == 2
        assert "name" in fields
        assert "age" in fields

    def test_extract_instance_fields_javascript_style(self):
        """Test extract_instance_fields with JavaScript this. prefix."""
        code = "this.x = x; this.y = y"
        assignment1 = create_mock_node("assignment_expression", "this.x = x")
        assignment2 = create_mock_node("assignment_expression", "this.y = y")
        body = create_mock_node("statement_block", code, [assignment1, assignment2])
        constructor = create_mock_node("method_definition", "constructor", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=constructor,
            instance_prefix="this.",
            assignment_node_types={"assignment_expression"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert len(fields) == 2
        assert "x" in fields
        assert "y" in fields

    def test_extract_instance_fields_nested_assignments(self):
        """Test extract_instance_fields finds assignments in nested blocks."""
        # if/else blocks with field assignments
        assignment1 = create_mock_node("assignment", "self.initialized = True")
        if_block = create_mock_node("if_statement", "if", [assignment1])
        assignment2 = create_mock_node("assignment", "self.value = 0")
        else_block = create_mock_node("else_clause", "else", [assignment2])
        body = create_mock_node("block", "body", [if_block, else_block])
        method = create_mock_node("function", "init", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=method,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert len(fields) == 2
        assert "initialized" in fields
        assert "value" in fields

    def test_extract_instance_fields_no_duplicates(self):
        """Test extract_instance_fields deduplicates field names."""
        code = "self.count = 0\nself.count = count"
        assignment1 = create_mock_node("assignment", "self.count = 0")
        assignment2 = create_mock_node("assignment", "self.count = count")
        body = create_mock_node("block", code, [assignment1, assignment2])
        method = create_mock_node("function", "init", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=method,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert len(fields) == 1
        assert "count" in fields

    def test_extract_instance_fields_none_node(self):
        """Test extract_instance_fields handles None node."""
        fields = FieldExtractor.extract_instance_fields(
            node=None,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert fields == []

    def test_extract_instance_fields_no_assignments(self):
        """Test extract_instance_fields when no assignments present."""
        expr = create_mock_node("expression", "print('hello')")
        body = create_mock_node("block", "body", [expr])
        method = create_mock_node("function", "func", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=method,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert fields == []

    def test_extract_instance_fields_ignores_other_assignments(self):
        """Test extract_instance_fields ignores non-instance assignments."""
        code = "self.x = 1\nlocal_var = 2\ny = 3"
        assignment1 = create_mock_node("assignment", "self.x = 1")
        assignment2 = create_mock_node("assignment", "local_var = 2")
        assignment3 = create_mock_node("assignment", "y = 3")
        body = create_mock_node("block", code, [assignment1, assignment2, assignment3])
        method = create_mock_node("function", "init", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=method,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text,
            get_node_type_fn=lambda n: n.type,
            get_node_children_fn=lambda n: n.children,
        )

        assert len(fields) == 1
        assert "x" in fields

    def test_extract_instance_fields_with_none_children(self):
        """Test extract_instance_fields handles None children gracefully."""
        # Create a node with None in children list (edge case)
        assignment = create_mock_node("assignment", "self.x = 1")

        # Mock get_node_children to return list with None for block, empty for assignment
        def get_children_with_none(n):
            if n is None:
                return []
            if n.type == "block":
                return [None, assignment, None]
            if n.type == "function":
                # For function, return the body with None children
                body = create_mock_node("block", "body")
                return [body]
            return []

        body = create_mock_node("block", "body")
        method = create_mock_node("function", "init", [body])

        fields = FieldExtractor.extract_instance_fields(
            node=method,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=lambda n: n.text if n else "",
            get_node_type_fn=lambda n: n.type if n else "",
            get_node_children_fn=get_children_with_none,
        )

        # Should still find the field, skipping None nodes
        assert len(fields) == 1
        assert "x" in fields


# ============================================================================
# ClassInfoBuilder Tests
# ============================================================================

class TestClassInfoBuilder:
    """Tests for ClassInfoBuilder utility class."""

    def test_with_config_returns_self(self):
        """Test with_config returns self for method chaining."""
        mock_analyzer = Mock()
        builder = ClassInfoBuilder(mock_analyzer)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        result = builder.with_config(config)

        assert result is builder
        assert builder.config == config

    def test_extract_raises_without_config(self):
        """Test extract raises ValueError when config not set."""
        mock_analyzer = Mock()
        builder = ClassInfoBuilder(mock_analyzer)

        node = create_mock_node("class_declaration", "class Foo")

        with pytest.raises(ValueError, match="Configuration must be set"):
            builder.extract(node, [], 0)

    def test_extract_simple_class(self):
        """Test extract with simple class (name only)."""
        # Create class: class Foo
        name_node = create_mock_node("identifier", "Foo")
        class_node = create_mock_node("class_declaration", "class Foo", [name_node])

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        assert isinstance(result, ClassInfo)
        assert result.name == "Foo"
        assert result.methods == []
        assert result.fields == []
        assert result.bases is None

    def test_extract_class_with_base(self):
        """Test extract class with base class."""
        # class Foo(Bar)
        name_node = create_mock_node("identifier", "Foo")
        base_name = create_mock_node("identifier", "Bar")
        base_list = create_mock_node("base_list", "Bar", [base_name])
        class_node = create_mock_node(
            "class_declaration", "class Foo(Bar)", [name_node, base_list]
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        assert result.name == "Foo"
        assert result.bases == ["Bar"]

    def test_extract_class_with_methods(self):
        """Test extract class with methods."""
        # class Foo { void bar() {} }
        name_node = create_mock_node("identifier", "Foo")
        method_node = create_mock_node("method_declaration", "void bar()")
        body = create_mock_node("declaration_list", "{...}", [method_node])
        class_node = create_mock_node(
            "class_declaration", "class Foo {...}", [name_node, body]
        )

        # Create mock method info
        mock_method = FunctionInfo(
            name="bar",
            signature="void bar()",
            parameters=[],
            return_type="void",
            doc=None,
            metrics={"line_count": 1, "cyclomatic_complexity": 1},
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)
        mock_analyzer.extract_function_info = Mock(return_value=mock_method)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        assert result.name == "Foo"
        assert len(result.methods) == 1
        assert result.methods[0].name == "bar"

    def test_extract_class_with_fields(self):
        """Test extract class with fields."""
        # class Foo { int x; string y; }
        name_node = create_mock_node("identifier", "Foo")
        field1 = create_mock_node("field_declaration", "int x")
        field1_id = create_mock_node("identifier", "x")
        field1.children = [field1_id]
        field2 = create_mock_node("field_declaration", "string y")
        field2_id = create_mock_node("identifier", "y")
        field2.children = [field2_id]
        body = create_mock_node("declaration_list", "{...}", [field1, field2])
        class_node = create_mock_node(
            "class_declaration", "class Foo {...}", [name_node, body]
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        assert result.name == "Foo"
        assert len(result.fields) == 2
        assert result.fields[0].name == "x"
        assert result.fields[1].name == "y"

    def test_extract_with_post_process_method(self):
        """Test extract with post_process_method callback."""
        # class Foo { __init__(self) { self.x = 1 } }
        name_node = create_mock_node("identifier", "Foo")
        method_node = create_mock_node("method_declaration", "__init__")
        body = create_mock_node("declaration_list", "{...}", [method_node])
        class_node = create_mock_node(
            "class_declaration", "class Foo {...}", [name_node, body]
        )

        mock_method = FunctionInfo(
            name="__init__",
            signature="__init__(self)",
            parameters=[],
            return_type=None,
            doc=None,
            metrics={"line_count": 1, "cyclomatic_complexity": 1},
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)
        mock_analyzer.extract_function_info = Mock(return_value=mock_method)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        # Track post_process calls
        post_process_calls = []

        def post_process(method, fields, member_node):
            post_process_calls.append((method.name, len(fields)))
            # Simulate adding a field
            fields.append(FieldInfo(name="x", type=None, doc=None))

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0, post_process_method=post_process)

        assert len(post_process_calls) == 1
        assert post_process_calls[0][0] == "__init__"
        assert len(result.fields) == 1
        assert result.fields[0].name == "x"

    def test_extract_field_with_property_identifier(self):
        """Test _extract_field handles property_identifier node types."""
        name_node = create_mock_node("identifier", "Foo")
        field_prop_id = create_mock_node("property_identifier", "prop")
        field = create_mock_node("field_declaration", "prop", [field_prop_id])
        body = create_mock_node("declaration_list", "{...}", [field])
        class_node = create_mock_node(
            "class_declaration", "class Foo {...}", [name_node, body]
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        assert len(result.fields) == 1
        assert result.fields[0].name == "prop"

    def test_extract_field_without_identifier(self):
        """Test _extract_field returns None when no identifier found."""
        name_node = create_mock_node("identifier", "Foo")
        # Field with no identifier or property_identifier children
        field_other = create_mock_node("other_node", "something")
        field = create_mock_node("field_declaration", "field", [field_other])
        body = create_mock_node("declaration_list", "{...}", [field])
        class_node = create_mock_node(
            "class_declaration", "class Foo {...}", [name_node, body]
        )

        mock_analyzer = Mock()
        mock_analyzer.get_node_children = lambda n: n.children
        mock_analyzer.get_node_type = lambda n: n.type
        mock_analyzer.get_text = lambda n: n.text
        mock_analyzer.get_documentation = Mock(return_value=None)

        config = ClassExtractionConfig(
            name_node_types={"identifier"},
            base_node_types={"base_list"},
            body_node_types={"declaration_list"},
            method_node_types={"method_declaration"},
            field_node_types={"field_declaration"},
        )

        builder = ClassInfoBuilder(mock_analyzer).with_config(config)
        result = builder.extract(class_node, [], 0)

        # Field without identifier should be skipped (None returned)
        assert len(result.fields) == 0
