"""
Analyzer for TypeScript source files.
"""
from typing import List, Optional

from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
)

from code_analysis.models import (
    ClassInfo,
    FieldInfo,
)

# TypeScript parameter extraction configuration
TYPESCRIPT_PARAM_CONFIG = {
    "param_list_types": ["formal_parameters"],
    "param_node_types": ["required_parameter", "optional_parameter", "rest_pattern"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type_annotation"],
    "default_node_types": ["assignment_pattern"],
    "splat_types": ["rest_pattern"],
}

# TypeScript class extraction configuration
TYPESCRIPT_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"identifier", "type_identifier"},
    base_node_types={"extends_clause"},
    body_node_types={"class_body", "interface_body"},
    method_node_types={"method_definition", "method_signature", "abstract_method_signature"},
    field_node_types={"field_definition", "public_field_definition", "private_field_definition", "property_signature"},
)


class TypeScriptClassInfoBuilder(ClassInfoBuilder):
    """
    TypeScript-specific class info builder that handles generics and type parameters.
    """

    def extract(self, node, siblings, idx, post_process_method=None):
        """
        Extract class information with TypeScript-specific features.

        Args:
            node: The class declaration AST node
            siblings: Sibling nodes for context
            idx: Index of this node among siblings
            post_process_method: Optional callback for processing methods

        Returns:
            ClassInfo with TypeScript-specific attributes (generics, inheritance)
        """
        # Call parent implementation to get base class info
        class_info = super().extract(node, siblings, idx, post_process_method)

        # Extract TypeScript-specific generics (<T, U, etc.>) with constraints
        generics = []
        base_types = []
        is_abstract = False
        attributes = []
        node_type = self.analyzer.get_node_type(node)

        # Check if this is an abstract class or interface
        if node_type == "abstract_class_declaration":
            is_abstract = True
        elif node_type == "interface_declaration":
            class_info.kind = "interface"

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Check for abstract modifier
            if child_type == "abstract":
                is_abstract = True

            # Extract decorators (TypeScript attributes)
            elif child_type == "decorator":
                decorator_text = self._extract_decorator(child)
                if decorator_text:
                    attributes.append(decorator_text)

            # Extract generics from type_parameters with constraints
            elif child_type == "type_parameters":
                for param in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(param) == "type_parameter":
                        generics.append(self._extract_generic_with_constraint(param))

            # Extract base classes from class_heritage
            elif child_type == "class_heritage":
                # TypeScript has: class_heritage -> extends_clause -> identifier
                for heritage_child in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(heritage_child) == "extends_clause":
                        for base_child in self.analyzer.get_node_children(heritage_child):
                            base_type = self.analyzer.get_node_type(base_child)
                            if base_type in {"identifier", "type_identifier"}:
                                base_types.append(self.analyzer.get_text(base_child))

        class_info.generics = generics if generics else None
        class_info.bases = base_types if base_types else class_info.bases
        class_info.is_abstract = is_abstract
        class_info.attributes = attributes if attributes else None
        return class_info

    def _extract_decorator(self, decorator_node):
        """
        Extract decorator text from a decorator node.

        Args:
            decorator_node: AST node representing a decorator

        Returns:
            String representation of the decorator (e.g., "@Entity")
        """
        # Get the decorator content (skip the @ symbol by getting children)
        for child in self.analyzer.get_node_children(decorator_node):
            child_type = self.analyzer.get_node_type(child)
            if child_type == "identifier":
                return f"@{self.analyzer.get_text(child)}"
            elif child_type == "call_expression":
                # Decorator with arguments: @decorator(args)
                return f"@{self.analyzer.get_text(child)}"
            elif child_type == "member_expression":
                # Decorator like @module.decorator
                return f"@{self.analyzer.get_text(child)}"
        return None

    def _extract_generic_with_constraint(self, type_param_node):
        """
        Extract generic type parameter with optional constraint.

        Args:
            type_param_node: AST node representing a type_parameter

        Returns:
            String representation of generic (e.g., "T" or "T extends BaseType")
        """
        param_name = None
        constraint = None

        for child in self.analyzer.get_node_children(type_param_node):
            child_type = self.analyzer.get_node_type(child)
            if child_type == "type_identifier":
                param_name = self.analyzer.get_text(child)
            elif child_type == "constraint":
                # Extract the constraint type (what follows "extends")
                # The constraint node contains the actual type, not "extends" keyword
                # For complex types (intersections, unions), get the full text
                constraint_children = self.analyzer.get_node_children(child)
                if constraint_children:
                    # Get the first non-keyword child (could be intersection_type, union_type, etc.)
                    for constraint_child in constraint_children:
                        constraint_child_type = self.analyzer.get_node_type(constraint_child)
                        # Skip the "extends" keyword node if present
                        if constraint_child_type not in {"extends"}:
                            constraint = self.analyzer.get_text(constraint_child)
                            break

        if param_name:
            if constraint:
                return f"{param_name} extends {constraint}"
            return param_name
        return self.analyzer.get_text(type_param_node)

    def _extract_field(self, field_node, siblings, idx):
        """
        Extract field information with TypeScript-specific features (access modifiers).

        Args:
            field_node: AST node representing a field
            siblings: List of sibling nodes for documentation
            idx: Index in siblings list

        Returns:
            FieldInfo object with access modifiers
        """
        field_name = None
        field_type = None
        access = None
        is_readonly = False
        attributes: List[str] = []

        # Extract documentation
        doc = self.analyzer.get_documentation(field_node, siblings, idx)

        # Look at preceding siblings for decorators (they come before the field in TypeScript)
        if siblings and idx > 0:
            # Look backwards from current position to find decorators
            i = idx - 1
            while i >= 0:
                sibling = siblings[i]
                sibling_type = self.analyzer.get_node_type(sibling)
                if sibling_type == "decorator":
                    # Decorators are found in reverse order, so insert at beginning
                    decorator_text = self._extract_decorator_from_field(sibling)
                    if decorator_text:
                        attributes.insert(0, decorator_text)
                    i -= 1
                else:
                    # Stop when we hit a non-decorator
                    break

        for child in self.analyzer.get_node_children(field_node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["identifier", "property_identifier"]:
                field_name = self.analyzer.get_text(child)
            elif child_type == "type_annotation":
                field_type = self._extract_field_type(child)
            elif child_type == "accessibility_modifier":
                access = self._extract_access_modifier(child)
            elif child_type == "readonly":
                is_readonly = True
            elif child_type == "decorator":
                # Some decorators may be children
                decorator_text = self._extract_decorator_from_field(child)
                if decorator_text:
                    attributes.append(decorator_text)

        access = self._format_access_string(access, is_readonly)

        if field_name:
            return FieldInfo(
                name=field_name,
                type=field_type,
                access=access,
                doc=doc,
                attributes=attributes if attributes else None
            )
        return None

    def _extract_decorator_from_field(self, decorator_node):
        """
        Extract decorator text from a field decorator node.

        Args:
            decorator_node: AST node representing a decorator

        Returns:
            String representation of the decorator (e.g., "@Column")
        """
        # Get the decorator content (skip the @ symbol by getting children)
        for child in self.analyzer.get_node_children(decorator_node):
            child_type = self.analyzer.get_node_type(child)
            if child_type == "identifier":
                return f"@{self.analyzer.get_text(child)}"
            elif child_type == "call_expression":
                # Decorator with arguments: @decorator(args)
                return f"@{self.analyzer.get_text(child)}"
            elif child_type == "member_expression":
                # Decorator like @module.decorator
                return f"@{self.analyzer.get_text(child)}"
        return None

    def _extract_field_type(self, type_annotation_node):
        """Extract field type from type_annotation node."""
        type_children = self.analyzer.get_node_children(type_annotation_node)
        if type_children and len(type_children) > 1:
            return self.analyzer.get_text(type_children[1])
        return None

    def _extract_access_modifier(self, accessibility_node):
        """Extract access modifier (public, private, protected) from accessibility_modifier node."""
        for modifier_child in self.analyzer.get_node_children(accessibility_node):
            modifier_text = self.analyzer.get_text(modifier_child).strip()
            if modifier_text in ("public", "private", "protected"):
                return modifier_text
        return None

    def _format_access_string(self, access, is_readonly):
        """Format access string with readonly modifier and default to public."""
        if access is None:
            access = "public"
        if is_readonly:
            access = f"{access} readonly"
        return access


class TypeScriptAnalyzer(JavaScriptAnalyzer):
    """
    Analyzer for TypeScript source files.
    Extends JavaScriptAnalyzer since TypeScript is a superset of JavaScript.
    """

    def get_language(self) -> str:
        return "typescript"

    def get_class_node_types(self):
        """Get TypeScript class node types including interfaces and abstract classes."""
        return ["class_declaration", "interface_declaration", "abstract_class_declaration"]

    def extract_class_info(self, node, siblings, idx) -> Optional[ClassInfo]:
        """
        Extract class information from a class declaration node.
        Uses builder pattern with TypeScript-specific features (generics, type parameters).
        """
        # Use TypeScript-specific builder to extract class info
        builder = TypeScriptClassInfoBuilder(self).with_config(TYPESCRIPT_CLASS_CONFIG)
        result: Optional[ClassInfo] = builder.extract(node, siblings, idx)
        return result

    def extract_function_info(self, node, siblings, idx):
        """
        Extract function information from a function declaration node.
        Extends JavaScript function extraction to handle TypeScript-specific features.
        """
        func_info = super().extract_function_info(node, siblings, idx)

        # Check node type to determine if it's an abstract method
        node_type = self.get_node_type(node)
        is_abstract = node_type in ("abstract_method_signature", "method_signature")
        attributes: List[str] = []

        # Look at preceding siblings for decorators (they come before the method in TypeScript)
        if siblings and idx > 0:
            # Look backwards from current position to find decorators
            i = idx - 1
            while i >= 0:
                sibling = siblings[i]
                sibling_type = self.get_node_type(sibling)
                if sibling_type == "decorator":
                    # Decorators are found in reverse order, so insert at beginning
                    decorator_text = self._extract_decorator_text(sibling)
                    if decorator_text:
                        attributes.insert(0, decorator_text)
                    i -= 1
                else:
                    # Stop when we hit a non-decorator
                    break

        # Add TypeScript-specific features like return type and access modifiers
        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            # Check for abstract modifier
            if child_type == "abstract":
                is_abstract = True

            # Extract decorators from children (some decorators may be children)
            elif child_type == "decorator":
                decorator_text = self._extract_decorator_text(child)
                if decorator_text:
                    attributes.append(decorator_text)

            elif child_type == "type_annotation":
                # Skip the colon, get the actual return type
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    func_info.return_type = self.get_text(type_children[1])

            # Extract access modifiers (public, private, protected)
            elif child_type == "accessibility_modifier":
                # Get the actual modifier text (public/private/protected)
                for modifier_child in self.get_node_children(child):
                    modifier_text = self.get_text(modifier_child).strip()
                    if modifier_text in ("public", "private", "protected"):
                        func_info.access = modifier_text
                        break

            # Check for readonly modifier
            elif child_type == "readonly":
                # Readonly can be combined with access modifiers
                if func_info.access:
                    func_info.access = f"{func_info.access} readonly"
                else:
                    func_info.access = "readonly"

        # TypeScript defaults to public if no access modifier specified
        if func_info.access is None:
            func_info.access = "public"

        # Set the abstract flag
        func_info.is_abstract = is_abstract

        # Set attributes if any decorators were found
        if attributes:
            func_info.attributes = attributes

        return func_info

    def _extract_decorator_text(self, decorator_node):
        """
        Extract decorator text from a decorator node.

        Args:
            decorator_node: AST node representing a decorator

        Returns:
            String representation of the decorator (e.g., "@readonly")
        """
        # Get the decorator content (skip the @ symbol by getting children)
        for child in self.get_node_children(decorator_node):
            child_type = self.get_node_type(child)
            if child_type == "identifier":
                return f"@{self.get_text(child)}"
            elif child_type == "call_expression":
                # Decorator with arguments: @decorator(args)
                return f"@{self.get_text(child)}"
            elif child_type == "member_expression":
                # Decorator like @module.decorator
                return f"@{self.get_text(child)}"
        return None

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function declaration node.
        Uses generic parameter extraction with TypeScript-specific type annotations.
        """
        # Use base class generic parameter extraction
        params = self._extract_parameters_generic(node, TYPESCRIPT_PARAM_CONFIG)

        # Fix parameter types to exclude the colon
        # The generic extraction gets ': number' but we want 'number'
        for param in params:
            if param.type and param.type.startswith(':'):
                # Remove leading colon and whitespace
                param.type = param.type.lstrip(': ')

        return params

    def extract_dependencies(self) -> list:
        """
        Extract import dependencies from the code.
        Extends JavaScript dependency extraction to handle TypeScript-specific imports.
        """
        deps = super().extract_dependencies()

        # Add TypeScript-specific imports (type imports)
        root = self.ast  # Use base class's parsed AST
        for node in self.get_node_children(root):
            if self.get_node_type(node) == "import_type":
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "string":
                        deps.append(self.get_text(child).strip('"\''))
        return deps