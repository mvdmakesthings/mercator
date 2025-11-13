"""
Analyzer for JavaScript source files.
"""

from typing import List, Optional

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
        Supports both public fields and private fields (# syntax).
        """
        field_name = None
        is_static = False
        decorators = []

        # Check if field is static by examining the node text
        node_text = self.analyzer.get_text(field_node)
        if node_text.strip().startswith('static'):
            is_static = True

        for fchild in self.analyzer.get_node_children(field_node):
            child_type = self.analyzer.get_node_type(fchild)
            if child_type in ("property_identifier", "private_property_identifier"):
                field_name = self.analyzer.get_text(fchild)
            elif child_type == "decorator":
                decorators.append(self.analyzer._extract_decorator(fchild))

        if field_name and field_name not in self.field_names:
            self.field_names.add(field_name)
            # Detect access modifier - private fields start with #
            access_modifier = self.analyzer._detect_access_modifier(field_name)
            return FieldInfo(
                name=field_name,
                type=None,  # JavaScript is dynamically typed
                doc=self.analyzer.get_documentation(field_node, siblings, idx),
                access=access_modifier,
                is_static=is_static,
                attributes=decorators if decorators else None,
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
                class_info = self.extract_class_info(node, siblings, idx)
                if class_info is not None:
                    classes.append(class_info)
        return classes

    def extract_class_info(self, node, siblings, idx) -> Optional[ClassInfo]:
        """
        Extract class information from a class declaration node.

        Uses JavaScriptClassInfoBuilder with custom base type handling and
        constructor field extraction. Also extracts decorators.
        """
        builder = JavaScriptClassInfoBuilder(self).with_config(JAVASCRIPT_CLASS_CONFIG)

        def post_process_method(method, fields, member_node):
            """Extract fields from constructor method."""
            if method.name == "constructor":
                constructor_fields = self.extract_fields_from_constructor(member_node)
                # Use the builder's field_names set to avoid duplicates
                for field in constructor_fields:
                    if field.name not in builder.field_names:  # type: ignore[attr-defined]
                        builder.field_names.add(field.name)  # type: ignore[attr-defined]
                        fields.append(field)

        # Extract class info using builder
        class_info: Optional[ClassInfo] = builder.extract(node, siblings, idx, post_process_method=post_process_method)

        # Only process if class_info is not None
        if class_info is None:
            return None

        # Extract class-level decorators
        decorators = []
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "decorator":
                decorators.append(self._extract_decorator(child))

        if decorators:
            class_info.attributes = decorators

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

        Detects and classifies methods by kind:
        - constructor: Constructor methods
        - getter: Get accessors
        - setter: Set accessors
        - generator: Generator methods (*)
        - async_generator: Async generator methods
        - method: Regular methods

        Also extracts decorators, access modifiers, and other attributes.
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []
        is_static = False
        is_async = False
        is_generator = False
        attributes = []
        decorators = []
        access_modifier = None
        method_kind = None

        # Check for modifiers by examining the node text and children
        # In JavaScript, "static" and "async" are keywords that appear before the method name
        node_text = self.get_text(node)

        # Simple approach: check if the node text starts with these keywords
        # This works because Tree-sitter preserves the original text
        if node_text.strip().startswith('static'):
            is_static = True
        if 'async' in node_text.split('(')[0]:  # Check if 'async' appears before parameters
            is_async = True

        # Check for generator methods (identified by * token)
        # Generator methods have syntax like: *methodName() or async *methodName()
        if '*' in node_text.split('(')[0]:
            is_generator = True

        # Check for getter/setter/constructor by examining child nodes
        # Tree-sitter represents these as special child nodes in method_definition
        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)
            if child_type == "get":
                attributes.append("getter")
                method_kind = "getter"
            elif child_type == "set":
                attributes.append("setter")
                method_kind = "setter"
            elif child_type in ("identifier", "property_identifier", "private_property_identifier"):
                func_name = self.get_text(child)
                # Check if this is a constructor
                if func_name == "constructor":
                    method_kind = "constructor"
                # Detect access modifier from naming conventions
                access_modifier = self._detect_access_modifier(func_name)
            elif child_type == "formal_parameters":
                parameters = self.get_parameters(child)
            elif child_type == "decorator":
                decorators.append(self._extract_decorator(child))

        # Determine method kind if not already set
        if method_kind is None:
            if is_generator and is_async:
                method_kind = "async_generator"
            elif is_generator:
                method_kind = "generator"
            else:
                method_kind = "method"

        # Add method kind to attributes
        if method_kind:
            attributes.append(method_kind)

        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
            is_static=is_static,
            is_async=is_async,
            attributes=(decorators + attributes) if (decorators or attributes) else None,
            access=access_modifier,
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

    def get_documentation(self, node, siblings, idx) -> Optional[Documentation]:
        """
        Extract documentation for a node, parsing JSDoc format.

        Overrides base class to parse JSDoc comments properly.

        Args:
            node: AST node
            siblings: List of sibling nodes
            idx: Index of the node in its siblings list

        Returns:
            Documentation object if found, None otherwise
        """
        if not self.config.extract_documentation:
            return None

        # Look for preceding comment
        if idx > 0 and self.get_node_type(siblings[idx - 1]) == "comment":
            comment_text = self.get_text(siblings[idx - 1]).strip()
            return self._parse_jsdoc(comment_text)

        return None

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

    def _detect_access_modifier(self, name: str) -> Optional[str]:
        """
        Detect access modifier based on JavaScript naming conventions.

        JavaScript uses naming conventions for private members:
        - Starting with # (ES2022 private fields): private
        - Starting with _ (convention): private
        - Otherwise: public

        Args:
            name: The name of the field or method

        Returns:
            Access modifier string or None
        """
        if not name:
            return None

        if name.startswith('#'):
            return "private"
        elif name.startswith('_'):
            return "private"
        else:
            return "public"

    def _extract_decorator(self, decorator_node) -> str:
        """
        Extract decorator information from a decorator node.

        Decorators in JavaScript/TypeScript appear as @decorator or @decorator(args).
        This method extracts the full decorator including arguments by examining
        the decorator node structure.

        For simple decorators: @decorator
        For decorators with args: @decorator(arg1, arg2) or @decorator({...})

        Args:
            decorator_node: AST node for the decorator

        Returns:
            String representation of the decorator including arguments
        """
        # Get the full text of the decorator, including @ symbol and arguments
        decorator_text = self.get_text(decorator_node)

        # The decorator node may contain:
        # - identifier: simple decorator like @component
        # - call_expression: decorator with arguments like @component({...})
        # We already get the full text, which includes all arguments

        # For more structured extraction in the future, we could parse:
        # for child in self.get_node_children(decorator_node):
        #     child_type = self.get_node_type(child)
        #     if child_type == "call_expression":
        #         # Extract function name and arguments separately
        #         pass

        return decorator_text

    def _parse_jsdoc(self, doc_text: str) -> Optional[Documentation]:
        """
        Parse JSDoc comments to extract documentation.

        JSDoc format:
        /**
         * Description
         * @param {type} name - description
         * @returns {type} description
         */

        Args:
            doc_text: Raw documentation text

        Returns:
            Documentation object with parsed content
        """
        if not doc_text:
            return None

        # Remove comment markers
        lines = doc_text.split('\n')
        cleaned_lines = []

        for line in lines:
            # Remove leading/trailing whitespace and comment markers
            line = line.strip()
            if line.startswith('/**') or line.startswith('*/'):
                continue
            if line.startswith('*'):
                line = line[1:].strip()
            cleaned_lines.append(line)

        # Join lines and split into summary and details
        full_text = '\n'.join(cleaned_lines).strip()

        if not full_text:
            return None

        # Split into summary (first paragraph) and details (rest)
        paragraphs = full_text.split('\n\n', 1)
        summary = paragraphs[0].strip()
        details = paragraphs[1].strip() if len(paragraphs) > 1 else None

        # Extract @tags into details if present
        if '@' in summary:
            # Find first @tag
            at_index = summary.find('@')
            if at_index > 0:
                details = summary[at_index:].strip()
                summary = summary[:at_index].strip()
            else:
                details = summary
                summary = "Documentation available"

        return Documentation(
            summary=summary or "No description",
            details=details
        )
