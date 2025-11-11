"""
Analyzer for Ruby source files.
"""

from typing import List, Any

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.ast_parser import get_ast_parser
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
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
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method definition nodes.
        This includes the method name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, parent in self.walk_ast(root):
            if self.get_node_type(node) == "method" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def is_class_child(self, node: Any) -> bool:
        """
        Check if a node is a direct child of a class definition.

        Uses BaseAnalyzer helper methods for consistency.
        """
        current = node
        parent = self.get_node_parent(current)
        while parent:
            if self.get_node_type(parent) == "class":
                return True
            current = parent
            parent = self.get_node_parent(current)
        return False

    def extract_class_info(self, node: Any, siblings: List[Any], idx: int) -> ClassInfo:
        """
        Extract class information from a class definition node.

        Uses BaseAnalyzer helper methods for consistency.
        """
        class_name = ""
        methods = []
        fields = []

        # Get class name from constant path node
        children = self.get_node_children(node)
        for child in children:
            if self.get_node_type(child) == "constant_path":
                class_name = self.get_text(child)
                break

        # Get doc comment
        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        # Extract methods and fields from class body
        for m_idx, child in enumerate(children):
            child_type = self.get_node_type(child)
            if child_type == "method":
                methods.append(self.extract_function_info(child, children, m_idx))
            elif child_type == "instance_variable":
                fields.append(self.extract_field_info(child))

        return ClassInfo(
            name=class_name,
            methods=methods,
            fields=fields,
            doc=doc,
        )

    def extract_field_info(self, node: Any) -> FieldInfo:
        """
        Extract field information from an instance variable node.

        Uses BaseAnalyzer helper methods for consistency.
        """
        name = self.get_text(node)
        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        return FieldInfo(
            name=name,
            type=None,  # Ruby is dynamically typed
            doc=doc,
        )

    def extract_function_info(self, node: Any, siblings: List[Any], idx: int) -> FunctionInfo:
        """
        Extract function information from a method definition node.

        Uses BaseAnalyzer helper methods for consistency.
        """
        func_name = ""
        parameters = []

        # Get method name
        children = self.get_node_children(node)
        for child in children:
            if self.get_node_type(child) == "identifier":
                func_name = self.get_text(child)
                break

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
        )

    def get_doc_comment(self, node: Any) -> str:
        """Get documentation comment for a node."""
        # Look for Ruby hash-style comments above the node
        comments = []
        current = node.prev_sibling
        while current and current.type == "comment":
            content = current.text.decode('utf-8').strip('# ')
            comments.insert(0, content)
            current = current.prev_sibling
        return '\n'.join(comments) if comments else ""

    def get_class_node_types(self) -> list:
        """Return Ruby class node types."""
        return ["class"]