"""
Analyzer for JavaScript source files.
"""

from typing import List

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    FieldExtractor,
)
from code_analysis.models import (
    ClassInfo,
    FieldInfo,
    FunctionInfo,
)

# JavaScript parameter extraction configuration
JAVASCRIPT_PARAM_CONFIG = {
    "param_list_types": ["formal_parameters"],
    "param_node_types": ["identifier", "assignment_pattern", "rest_pattern"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type_annotation"],
    "default_node_types": ["assignment_pattern"],
    "splat_types": ["rest_pattern"],
}

# JavaScript class extraction configuration
JAVASCRIPT_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"identifier"},
    base_node_types={"class_heritage"},
    body_node_types={"class_body"},
    method_node_types={"method_definition"},
    field_node_types={"field_definition"}
)


class JavaScriptClassInfoBuilder(ClassInfoBuilder):
    """JavaScript-specific class info builder that handles field extraction."""

    def __init__(self, analyzer):
        super().__init__(analyzer)
        self.field_names = set()  # Track field names to avoid duplicates

    def extract(self, node, siblings, idx, post_process_method=None):
        """Extract with field name tracking reset."""
        self.field_names = set()
        return super().extract(node, siblings, idx, post_process_method)

    def _extract_field(self, field_node, siblings, idx):
        """
        Extract field from field_definition nodes.

        In JavaScript, fields can be defined in the class body or through
        this.field assignments in the constructor.
        """
        field_name = None
        for fchild in self.analyzer.get_node_children(field_node):
            if self.analyzer.get_node_type(fchild) == "property_identifier":
                field_name = self.analyzer.get_text(fchild)
                break
        if field_name and field_name not in self.field_names:
            self.field_names.add(field_name)
            return FieldInfo(
                name=field_name,
                type=None,  # JavaScript is dynamically typed
                doc=self.analyzer.get_documentation(field_node, siblings, idx),
            )
        return None


class JavaScriptAnalyzer(BaseAnalyzer):
    """
    Analyzer for JavaScript source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def get_language(self) -> str:
        """Return the language identifier."""
        return "javascript"

    def get_class_node_types(self) -> List[str]:
        """Get JavaScript class node types."""
        return ["class_declaration"]

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class declaration nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) in self.get_class_node_types():
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_class_info(self, node, siblings, idx) -> ClassInfo:
        """
        Extract class information from a class declaration node.

        Uses JavaScriptClassInfoBuilder with custom base type handling and
        constructor field extraction.
        """
        def post_process_method(method, fields, member_node):
            """Extract fields from constructor method."""
            if method.name == "constructor":
                constructor_fields = self.extract_fields_from_constructor(member_node)
                # Use the builder's field_names set to avoid duplicates
                for field in constructor_fields:
                    if field.name not in builder.field_names:
                        builder.field_names.add(field.name)
                        fields.append(field)

        builder = JavaScriptClassInfoBuilder(self).with_config(JAVASCRIPT_CLASS_CONFIG)

        # Extract class info using builder
        class_info = builder.extract(node, siblings, idx, post_process_method=post_process_method)

        # Post-process base types to handle member_expression and call_expression
        # which the generic builder doesn't handle
        if class_info.bases:
            fixed_bases = []
            for child in self.get_node_children(node):
                if self.get_node_type(child) == "class_heritage":
                    for base in self.get_node_children(child):
                        base_type = self.get_node_type(base)
                        if base_type == "identifier":
                            fixed_bases.append(self.get_text(base))
                        # Handle member expressions like extends Parent.Base
                        elif base_type in ["member_expression", "call_expression"]:
                            fixed_bases.append(self.get_text(base))
            class_info.bases = fixed_bases if fixed_bases else None

        return class_info

    def extract_fields_from_constructor(self, constructor_node) -> List[FieldInfo]:
        """
        Extract field declarations from the constructor method.
        In JavaScript, fields are declared with this.fieldName = value.
        """
        field_names = FieldExtractor.extract_instance_fields(
            node=constructor_node,
            instance_prefix="this.",
            assignment_node_types={"assignment_expression"},
            get_text_fn=self.get_text,
            get_node_type_fn=self.get_node_type,
            get_node_children_fn=self.get_node_children
        )

        return [FieldInfo(name=name, type=None, doc=None) for name in field_names]

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from function declaration nodes.
        This includes the function name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) == "function_declaration" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_function_info(self, node, siblings, idx) -> FunctionInfo:
        """
        Extract function information from a function or method declaration node.
        Detects static, async, getter, and setter modifiers for methods.
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []
        is_static = False
        is_async = False
        attributes = []

        # Check for modifiers by examining the node text and children
        # In JavaScript, "static" and "async" are keywords that appear before the method name
        node_text = self.get_text(node)

        # Simple approach: check if the node text starts with these keywords
        # This works because Tree-sitter preserves the original text
        if node_text.strip().startswith('static'):
            is_static = True
        if 'async' in node_text.split('(')[0]:  # Check if 'async' appears before parameters
            is_async = True

        # Check for getter/setter by examining child nodes
        # Tree-sitter represents these as 'get' or 'set' child nodes in method_definition
        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)
            if child_type == "get":
                attributes.append("getter")
            elif child_type == "set":
                attributes.append("setter")
            elif child_type in ("identifier", "property_identifier"):
                func_name = self.get_text(child)
            elif child_type == "formal_parameters":
                parameters = self.get_parameters(child)

        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
            is_static=is_static,
            is_async=is_async,
            attributes=attributes if attributes else None,
        )

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function declaration node.

        Uses the generic parameter extraction with JavaScript-specific configuration
        to handle patterns like default parameters and rest parameters (...args).

        Args:
            node: AST node for the parameters

        Returns:
            List of MethodParameter objects
        """
        return self._extract_parameters_generic(node, JAVASCRIPT_PARAM_CONFIG)

    def extract_dependencies(self) -> List[str]:
        """
        Extract import dependencies from the code.
        Focus on source modules rather than the imported names.
        """
        deps = []
        for node, _, _, _ in self.walk_ast(self.ast):
            if self.get_node_type(node) == "import_statement":
                module_found = False

                # Look for the source module (like 'module-name' in import ... from 'module-name')
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "string":
                        # Extract the module name, removing quotes
                        module_name = self.get_text(child).strip('\'"')
                        deps.append(module_name)
                        module_found = True

                # If no module was found, it might be a different import syntax
                if not module_found:
                    # Try to find it in a different way
                    node_text = self.get_text(node)
                    # Just capture the entire import statement as a fallback
                    deps.append(node_text)

        return deps
