"""
Analyzer for Python source files.
"""

from __future__ import annotations

from typing import Any, List, Optional

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.python_docstring_parser import PythonDocstringParser
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    FieldExtractor,
    TreeWalker,
)
from code_analysis.models import (
    AnyDocumentation,
    ClassInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
    ParameterDoc,
    StructuredDocumentation,
)

# Python parameter extraction configuration
PYTHON_PARAM_CONFIG = {
    "param_list_types": ["parameters"],
    "param_node_types": ["identifier", "default_parameter", "typed_parameter", "typed_default_parameter"],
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
        Extract class-level field from expression_statement containing an assignment.

        Python class-level variables are defined via assignment statements in the class body.
        This method checks if an expression_statement contains an assignment and extracts
        the field name and documentation.

        Args:
            field_node: AST node representing an expression_statement
            siblings: Sibling nodes for documentation extraction
            idx: Index of this node among siblings

        Returns:
            FieldInfo object if assignment found, None otherwise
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
                class_info = self.extract_class_info(node, siblings, idx)
                if class_info is not None:
                    classes.append(class_info)
        return classes

    def extract_class_info(self, node: Any, siblings: List[Any], idx: int) -> Optional[ClassInfo]:
        """
        Extract class information from a class definition node.

        Uses ClassInfoBuilder with Python-specific configuration and post-processing
        to extract fields from __init__ method (self.field assignments).

        Args:
            node: The class_definition AST node
            siblings: Sibling nodes for context
            idx: Index of this node among siblings

        Returns:
            ClassInfo object with all class members, or None if extraction fails
        """
        def post_process_method(method, fields, member_node):
            """
            Extract instance fields from __init__ method's self assignments.

            Args:
                method: The extracted FunctionInfo for the method
                fields: List to append extracted fields to (modified in-place)
                member_node: AST node for the method definition
            """
            if method.name == "__init__":
                init_fields = self.extract_fields_from_init(member_node)
                fields.extend(init_fields)

        builder = PythonClassInfoBuilder(self).with_config(PYTHON_CLASS_CONFIG)
        result: Optional[ClassInfo] = builder.extract(node, siblings, idx, post_process_method=post_process_method)
        return result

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

    def extract_function_info(self, node: Any, siblings: List[Any], idx: int) -> FunctionInfo:
        """
        Extract function information from a function definition node.

        Extracts name, parameters, return type annotation, and documentation.
        Merges type annotations from function signature with parsed docstring types.

        Args:
            node: The function_definition AST node
            siblings: Sibling nodes for documentation extraction
            idx: Index of this node among siblings

        Returns:
            FunctionInfo object with complete function metadata
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []
        return_type = None

        for child, child_type in TreeWalker.iterate_children_with_type(node, self.get_node_type):
            if child_type == "identifier":
                func_name = self.get_text(child)
            elif child_type == "parameters":
                parameters = self.get_parameters(child)
            elif child_type == "type":
                # This is the return type annotation (after ->)
                return_type = self.get_text(child)

        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
            return_type=return_type,
        )

    def get_parameters(self, node: Any) -> List[Any]:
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
        deps: List[str] = []

        for node, _, _, _ in self.walk_ast(self.ast):
            node_type = self.get_node_type(node)

            if node_type == "import_statement":
                self._extract_from_import_statement(node, deps)
            elif node_type == "import_from_statement":
                self._extract_from_import_from_statement(node, deps)

        return deps

    def _extract_from_import_statement(self, node: Any, deps: List[str]) -> None:
        """Extract dependencies from regular import statements (import x, import y as z)."""
        for child, child_type in TreeWalker.iterate_children_with_type(node, self.get_node_type):
            if child_type == "dotted_name":
                module_name = self.get_text(child).split('.')[0]
                if module_name not in deps:
                    deps.append(module_name)
            elif child_type == "aliased_import":
                self._extract_from_aliased_import(child, deps)

    def _extract_from_aliased_import(self, node: Any, deps: List[str]) -> None:
        """Extract dependencies from aliased imports (import x as y)."""
        for subchild in self.get_node_children(node):
            if self.get_node_type(subchild) == "dotted_name":
                module_name = self.get_text(subchild).split('.')[0]
                if module_name not in deps:
                    deps.append(module_name)
                break

    def _extract_from_import_from_statement(self, node: Any, deps: List[str]) -> None:
        """Extract dependencies from 'from x import y' statements."""
        children = self.get_node_children(node)

        for i, child in enumerate(children):
            child_type = self.get_node_type(child)

            if child_type in ["dotted_name", "identifier", "relative_import"]:
                child_text = self.get_text(child).strip()
                if child_text and child_text != "import":
                    # Check if we haven't seen "import" keyword yet in previous siblings
                    has_seen_import = any(
                        self.get_text(children[j]).strip() == "import"
                        for j in range(i)
                    )
                    if not has_seen_import:
                        # Strip leading dots for relative imports
                        module = child_text.lstrip('.')
                        if module and module not in deps:
                            deps.append(module)
                        break

    def get_documentation(self, node: Any, siblings: List[Any], idx: int) -> Optional[AnyDocumentation]:
        """
        Extract documentation for a Python node, supporting structured docstrings.

        Parses Google, NumPy, and reStructuredText docstring formats and extracts
        structured documentation including parameters, returns, and exceptions.
        Merges type information from AST type hints with docstring types.

        Args:
            node: AST node
            siblings: List of sibling nodes
            idx: Index of the node in its siblings list

        Returns:
            StructuredDocumentation for formatted docstrings, Documentation for
            simple text, or None if no documentation found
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
                                docstring = self._clean_docstring(docstring)

                                # Try to parse as structured docstring
                                parser = PythonDocstringParser()
                                structured_doc = parser.parse(docstring)

                                if structured_doc:
                                    # Merge with AST type hints if available
                                    self._merge_type_hints(node, structured_doc)
                                    return structured_doc
                                else:
                                    # Return simple documentation
                                    return Documentation(summary=docstring)

        # Fallback to looking at comments
        if idx > 0 and self.get_node_type(siblings[idx - 1]) == "comment":
            summary = self.get_text(siblings[idx - 1]).strip()
            return Documentation(summary=summary)

        return None

    def _clean_docstring(self, docstring: str) -> str:
        """
        Clean a raw docstring by removing quotes and normalizing indentation.

        Args:
            docstring: Raw docstring text with quotes

        Returns:
            Cleaned docstring text
        """
        # Remove triple quotes
        docstring = docstring.strip()
        if docstring.startswith('"""') or docstring.startswith("'''"):
            docstring = docstring[3:]
        if docstring.endswith('"""') or docstring.endswith("'''"):
            docstring = docstring[:-3]

        # Split into lines and find minimum indentation
        lines = docstring.split("\n")
        if not lines:
            return ""

        # Remove leading/trailing blank lines
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()

        if not lines:
            return ""

        # Find minimum indentation (excluding first line which may not be indented)
        min_indent_val = float("inf")
        for _, line in enumerate(lines[1:], start=1):
            if line.strip():  # Only consider non-empty lines
                indent = len(line) - len(line.lstrip())
                min_indent_val = min(min_indent_val, indent)

        # If no indented lines found, use 0
        min_indent: int = 0 if min_indent_val == float("inf") else int(min_indent_val)

        # Remove common indentation
        cleaned_lines = [lines[0]]  # First line keeps its formatting
        for line in lines[1:]:
            if line.strip():
                cleaned_lines.append(line[min_indent:])
            else:
                cleaned_lines.append("")

        return "\n".join(cleaned_lines).strip()

    def _merge_type_hints(self, node: Any, structured_doc: StructuredDocumentation) -> None:
        """
        Merge AST type hints into structured documentation parameters.

        If a function has type annotations in its signature, prefer those over
        types extracted from docstrings.

        Args:
            node: Function/method AST node
            structured_doc: StructuredDocumentation to update with type hints
        """
        # Extract parameters from AST
        ast_params = {}
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "parameters":
                for param_child, param_type in TreeWalker.iterate_children_with_type(child, self.get_node_type):

                    if param_type == "typed_parameter":
                        # Extract parameter name and type
                        param_name = None
                        param_type_str = None

                        for typed_child, child_type in TreeWalker.iterate_children_with_type(param_child, self.get_node_type):
                            if child_type == "identifier":
                                param_name = self.get_text(typed_child)
                            elif child_type == "type":
                                param_type_str = self.get_text(typed_child)

                        if param_name:
                            ast_params[param_name] = param_type_str

                    elif param_type == "default_parameter":
                        # May have a typed_parameter inside
                        for default_child in self.get_node_children(param_child):
                            if self.get_node_type(default_child) == "typed_parameter":
                                param_name = None
                                param_type_str = None

                                for typed_child, child_type in TreeWalker.iterate_children_with_type(default_child, self.get_node_type):
                                    if child_type == "identifier":
                                        param_name = self.get_text(typed_child)
                                    elif child_type == "type":
                                        param_type_str = self.get_text(typed_child)

                                if param_name:
                                    ast_params[param_name] = param_type_str

                    elif param_type == "identifier":
                        # Simple parameter without type hint
                        param_name = self.get_text(param_child)
                        ast_params[param_name] = None

        # Merge AST type hints into documentation parameters
        for param_name, ast_type in ast_params.items():
            if param_name in structured_doc.parameters:
                # Prefer AST type over docstring type if available
                if ast_type:
                    structured_doc.parameters[param_name].type = ast_type
            elif param_name not in ("self", "cls"):
                # Parameter has type hint but no documentation
                # Add minimal parameter doc with type
                structured_doc.parameters[param_name] = ParameterDoc(
                    name=param_name,
                    type=ast_type,
                    description="",
                )

        # Extract return type from AST
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "type":
                # This is the return type annotation
                return_type_str = self.get_text(child)
                if structured_doc.returns:
                    # Prefer AST type over docstring type
                    structured_doc.returns.type = return_type_str
                # Note: We don't create a return doc if it doesn't exist in docstring


    def extract_fields_from_init(self, init_node: Any) -> List[FieldInfo]:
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