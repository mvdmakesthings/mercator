"""
Analyzer for Ruby source files.
"""

from typing import List, Any

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.utils import ClassExtractionConfig, ClassInfoBuilder
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
)

# Ruby class extraction configuration
RUBY_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"constant", "constant_path"},
    base_node_types=set(),  # Ruby doesn't use same structure for bases
    body_node_types=set(),  # Ruby class body is different
    method_node_types={"method", "singleton_method"},  # Include both instance and class methods
    field_node_types={"instance_variable"}
)


class RubyClassInfoBuilder(ClassInfoBuilder):
    """Ruby-specific class info builder."""

    def extract(self, node, siblings, idx, post_process_method=None):
        """
        Ruby has a simpler structure - methods and fields are direct children.

        Override to handle Ruby's flat structure without a body node.
        """
        from code_analysis.models import ClassInfo, Documentation

        if not self.config:
            raise ValueError("Configuration must be set via with_config() before extraction")

        children = self.analyzer.get_node_children(node)

        # Extract class components using helper methods
        class_name = self._extract_class_name(children)
        if not class_name:
            return None

        bases = self._extract_bases(children)
        doc_text = self.analyzer.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        methods, fields = self._extract_members(children)

        return ClassInfo(
            name=class_name,
            methods=methods,
            fields=fields,
            bases=bases if bases else None,
            doc=doc,
        )

    def _extract_class_name(self, children):
        """Extract class name from constant or constant_path node."""
        for child in children:
            child_type = self.analyzer.get_node_type(child)
            if child_type in {"constant", "constant_path"}:
                return self.analyzer.get_text(child)
        return ""

    def _extract_bases(self, children):
        """Extract base classes from superclass node."""
        bases = []
        for child in children:
            if self.analyzer.get_node_type(child) == "superclass":
                superclass_children = self.analyzer.get_node_children(child)
                for sc_child in superclass_children:
                    sc_child_type = self.analyzer.get_node_type(sc_child)
                    if sc_child_type in {"constant", "scope_resolution"}:
                        bases.append(self.analyzer.get_text(sc_child))
                        break
        return bases

    def _extract_members(self, children):
        """Extract methods and fields from body_statement or direct children."""
        methods = []
        fields = []

        for m_idx, child in enumerate(children):
            child_type = self.analyzer.get_node_type(child)

            # Methods/fields inside body_statement
            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                for b_idx, body_child in enumerate(body_children):
                    self._process_member(body_child, body_children, b_idx, methods, fields)

            # Direct child methods/fields
            elif child_type in {"method", "singleton_method", "instance_variable"}:
                self._process_member(child, children, m_idx, methods, fields)

        return methods, fields

    def _process_member(self, node, siblings, idx, methods, fields):
        """Process a single member node (method or field)."""
        node_type = self.analyzer.get_node_type(node)
        if node_type in {"method", "singleton_method"}:
            method = self.analyzer.extract_function_info(node, siblings, idx)
            methods.append(method)
        elif node_type == "instance_variable":
            field = self._extract_field(node, siblings, idx)
            if field:
                fields.append(field)

    def _extract_field(self, field_node, siblings, idx):
        """Extract instance variable field."""
        name = self.analyzer.get_text(field_node)
        doc_text = self.analyzer.get_doc_comment(field_node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        return FieldInfo(
            name=name,
            type=None,  # Ruby is dynamically typed
            doc=doc,
        )


class RubyAnalyzer(BaseAnalyzer):
    """
    Analyzer for Ruby source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def get_language(self) -> str:
        return "ruby"

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, parent in self.walk_ast(root):
            if self.get_node_type(node) == "class":
                class_info = self.extract_class_info(node, siblings, idx)
                # Filter out None values (e.g., "class" keyword tokens)
                if class_info is not None:
                    classes.append(class_info)
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method definition nodes.
        This includes both instance methods and class methods (singleton_method).
        """
        functions = []
        for node, siblings, idx, parent in self.walk_ast(root):
            node_type = self.get_node_type(node)
            if node_type in {"method", "singleton_method"} and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_class_info(self, node: Any, siblings: List[Any], idx: int) -> ClassInfo:
        """
        Extract class information from a class definition node.

        Uses RubyClassInfoBuilder for consistent extraction pattern.
        """
        builder = RubyClassInfoBuilder(self).with_config(RUBY_CLASS_CONFIG)
        return builder.extract(node, siblings, idx)

    def extract_function_info(self, node: Any, siblings: List[Any], idx: int) -> FunctionInfo:
        """
        Extract function information from a method definition node.

        Uses BaseAnalyzer helper methods for consistency.
        Marks singleton_method nodes (class methods) as static.
        """
        func_name = ""
        parameters = []

        # Check if this is a class method (singleton_method node)
        node_type = self.get_node_type(node)
        is_static = (node_type == "singleton_method")

        # Get method name
        children = self.get_node_children(node)
        for child in children:
            child_type = self.get_node_type(child)
            # For singleton_method, skip the 'self' or class name prefix
            # and get the actual method identifier
            if child_type == "identifier":
                func_name = self.get_text(child)
                break
            # For singleton methods like "def self.method_name", there might be
            # other node types before the identifier
            elif child_type in {"self", "constant"}:
                continue

        # Get parameters from parameters list
        for child in children:
            if self.get_node_type(child) == "method_parameters":
                param_children = self.get_node_children(child)
                for param in param_children:
                    if self.get_node_type(param) == "identifier":
                        parameters.append(MethodParameter(
                            name=self.get_text(param),
                            type=None,  # Ruby is dynamically typed
                        ))

        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        return FunctionInfo(
            name=func_name,
            parameters=parameters,
            doc=doc,
            signature=self.get_text(node),
            metrics={},  # Metrics will be calculated later in analyze()
            is_static=is_static,
        )

    def get_doc_comment(self, node: Any) -> str:
        """Get documentation comment for a node."""
        # Look for Ruby hash-style comments above the node
        comments: List[str] = []
        current = node.prev_sibling
        while current and current.type == "comment":
            content = current.text.decode('utf-8').strip('# ')
            comments.insert(0, content)
            current = current.prev_sibling
        return '\n'.join(comments) if comments else ""

    def get_class_node_types(self) -> list:
        """Return Ruby class node types."""
        return ["class"]