"""
Analyzer for Python source files.
"""

from typing import Any, List, Optional

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    FieldExtractor,
)
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)

# Python parameter extraction configuration
PYTHON_PARAM_CONFIG = {
    "param_list_types": ["parameters"],
    "param_node_types": ["identifier", "default_parameter", "typed_parameter"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type"],
    "default_node_types": ["default_parameter"],
    "splat_types": ["list_splat_pattern", "dictionary_splat_pattern", "list_splat", "dictionary_splat"],
}

# Python class extraction configuration
PYTHON_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"identifier"},
    base_node_types={"argument_list"},
    body_node_types={"block"},
    method_node_types={"function_definition"},
    field_node_types={"expression_statement"}
)


class PythonClassInfoBuilder(ClassInfoBuilder):
    """Python-specific class info builder that handles expression_statement fields."""

    def _extract_field(self, field_node: Any, siblings: List[Any], idx: int) -> Optional[FieldInfo]:
        """
        Extract field from expression_statement nodes that contain assignments.

        In Python, class-level variables are assigned in expression_statement nodes.
        """
        # Check if this expression_statement contains an assignment
        if field_node.children and self.analyzer.get_node_type(field_node.children[0]) == "assignment":
            field_name = None
            for fchild in self.analyzer.get_node_children(field_node.children[0]):
                if self.analyzer.get_node_type(fchild) == "identifier":
                    field_name = self.analyzer.get_text(fchild)
                    break
            if field_name:
                return FieldInfo(
                    name=field_name,
                    type=None,  # Python is dynamically typed
                    doc=self.analyzer.get_documentation(field_node, siblings, idx),
                )
        return None


class PythonAnalyzer(BaseAnalyzer):
    """
    Analyzer for Python source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def get_language(self) -> str:
        """Return the language identifier."""
        return "python"

    def get_class_node_types(self) -> List[str]:
        """Get Python class node types."""
        return ["class_definition"]

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) in self.get_class_node_types():
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_class_info(self, node, siblings, idx) -> ClassInfo:
        """
        Extract class information from a class definition node.

        Uses ClassInfoBuilder with Python-specific configuration and post-processing
        for __init__ field extraction.
        """
        def post_process_method(method, fields, member_node):
            """Extract fields from __init__ method."""
            if method.name == "__init__":
                init_fields = self.extract_fields_from_init(member_node)
                fields.extend(init_fields)

        builder = PythonClassInfoBuilder(self).with_config(PYTHON_CLASS_CONFIG)
        return builder.extract(node, siblings, idx, post_process_method=post_process_method)

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from function definition nodes.
        This includes the function name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) == "function_definition" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_function_info(self, node, siblings, idx) -> FunctionInfo:
        """
        Extract function information from a function definition node.
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)
            if child_type == "identifier":
                func_name = self.get_text(child)
            elif child_type == "parameters":
                parameters = self.get_parameters(child)

        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
        )

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function definition node.

        Uses the generic parameter extraction with Python-specific configuration
        to handle patterns like *args and **kwargs.

        Args:
            node: AST node for the parameters

        Returns:
            List of MethodParameter objects
        """
        return self._extract_parameters_generic(node, PYTHON_PARAM_CONFIG)

    def extract_dependencies(self) -> List[str]:
        """
        Extract import dependencies from the code.
        This extracts the module names rather than individual imported names.
        """
        deps = []

        for node, _, _, _ in self.walk_ast(self.ast):
            node_type = self.get_node_type(node)

            # Regular import (import x, import y as z)
            if node_type == "import_statement":
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "dotted_name":
                        module_name = self.get_text(child).split('.')[0]  # Get the root module
                        if module_name not in deps:
                            deps.append(module_name)
                    elif self.get_node_type(child) == "aliased_import":
                        # For aliased imports like "import x as y"
                        for subchild in self.get_node_children(child):
                            if self.get_node_type(subchild) == "dotted_name":
                                module_name = self.get_text(subchild).split('.')[0]
                                if module_name not in deps:
                                    deps.append(module_name)
                                break

            # From import (from x import y, from x.y import z)
            elif node_type == "import_from_statement":
                # Get the module being imported from
                # The first dotted_name or identifier (that's not "import") is the module
                module = None
                children = self.get_node_children(node)

                for i, child in enumerate(children):
                    child_type = self.get_node_type(child)

                    # Get the module name (including relative imports)
                    if child_type in ["dotted_name", "identifier", "relative_import"]:
                        # Make sure it's not after an "import" keyword or aliased_import
                        # Also check it's not an "import" keyword node itself
                        child_text = self.get_text(child).strip()
                        if child_text and child_text != "import":
                            # Check if next sibling is "import" keyword - if so, this is the module
                            # or if we haven't seen "import" yet in previous siblings
                            has_seen_import = any(
                                self.get_text(children[j]).strip() == "import"
                                for j in range(i)
                            )
                            if not has_seen_import:
                                # Strip leading dots for relative imports (e.g., ".local_module" -> "local_module")
                                module = child_text.lstrip('.')
                                break

                if module and module not in deps:
                    deps.append(module)

        return deps

    def get_documentation(self, node, siblings, idx) -> Optional[Documentation]:
        """
        Extract documentation for a Python node. In Python, docstrings come after
        the definition, not before like in many other languages.

        Args:
            node: AST node
            siblings: List of sibling nodes
            idx: Index of the node in its siblings list

        Returns:
            Documentation object if found, None otherwise
        """
        if not self.config.extract_documentation:
            return None

        # For classes and functions, look for a docstring within the body
        if self.get_node_type(node) in ["class_definition", "function_definition"]:
            for child in self.get_node_children(node):
                if self.get_node_type(child) == "block":
                    # Check if the first child of the block is a string/docstring
                    if child.children and len(child.children) > 0:
                        first_child = child.children[0]
                        if self.get_node_type(first_child) == "expression_statement":
                            string_child = first_child.children[0] if first_child.children else None
                            if string_child and self.get_node_type(string_child) == "string":
                                docstring = self.get_text(string_child)
                                # Clean up quotes and indentation
                                docstring = docstring.strip('"""').strip("'''").strip()
                                return Documentation(summary=docstring)

        # Fallback to looking at comments
        if idx > 0 and self.get_node_type(siblings[idx - 1]) == "comment":
            summary = self.get_text(siblings[idx - 1]).strip()
            return Documentation(summary=summary)

        return None


    def extract_fields_from_init(self, init_node) -> List[FieldInfo]:
        """
        Extract field declarations from the __init__ method.
        In Python, fields are declared with self.field = value.
        """
        field_names = FieldExtractor.extract_instance_fields(
            node=init_node,
            instance_prefix="self.",
            assignment_node_types={"assignment"},
            get_text_fn=self.get_text,
            get_node_type_fn=self.get_node_type,
            get_node_children_fn=self.get_node_children
        )

        return [FieldInfo(name=name, type=None, doc=None) for name in field_names]