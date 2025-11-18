"""
Analyzer for TypeScript source files.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from tree_sitter import Node

from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.typescript_types import TypeScriptTypeExtractor
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    TreeWalker,
)

from code_analysis.models import (
    ClassInfo,
    FieldInfo,
    FunctionInfo,
)

from code_analysis.language_models.typescript_models import (
    InterfaceInfo,
    NamespaceInfo,
    TypeParameter,
    TypeScriptClassInfo,
    TypeScriptFieldInfo,
    TypeScriptMethodInfo,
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

    def extract(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        post_process_method: Optional[Any] = None
    ) -> Optional[ClassInfo]:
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

        for child, child_type in TreeWalker.iterate_children_with_type(node, self.analyzer.get_node_type):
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
                # Use type extractor for full type parameter extraction
                if hasattr(self.analyzer, 'type_extractor'):
                    type_params = self.analyzer.type_extractor.extract_type_parameters(child)
                    # Convert to string format for backward compatibility
                    for param_dict in type_params:
                        param_str = param_dict['name']
                        if param_dict.get('constraint'):
                            constraint_text = self._type_dict_to_string(param_dict['constraint'])
                            param_str = f"{param_str} extends {constraint_text}"
                        if param_dict.get('default'):
                            default_text = self._type_dict_to_string(param_dict['default'])
                            param_str = f"{param_str} = {default_text}"
                        generics.append(param_str)
                else:
                    # Fallback to old method
                    for param, param_type in TreeWalker.iterate_children_with_type(child, self.analyzer.get_node_type):
                        if param_type == "type_parameter":
                            generics.append(self._extract_generic_with_constraint(param))

            # Extract base classes from class_heritage
            elif child_type == "class_heritage":
                # TypeScript has: class_heritage -> extends_clause -> identifier
                for heritage_child, heritage_type in TreeWalker.iterate_children_with_type(child, self.analyzer.get_node_type):
                    if heritage_type == "extends_clause":
                        for base_child, base_type in TreeWalker.iterate_children_with_type(heritage_child, self.analyzer.get_node_type):
                            if base_type in {"identifier", "type_identifier"}:
                                base_types.append(self.analyzer.get_text(base_child))

        class_info.generics = generics if generics else None
        class_info.bases = base_types if base_types else class_info.bases
        class_info.is_abstract = is_abstract
        class_info.attributes = attributes if attributes else None
        return class_info

    def _extract_decorator(self, decorator_node: Node) -> Optional[str]:
        """
        Extract decorator text from a decorator node with full argument preservation.

        Args:
            decorator_node: AST node representing a decorator

        Returns:
            String representation of the decorator with arguments (e.g., "Entity" or "Table('users')")
        """
        # Get the decorator content (skip the @ symbol by getting children)
        for child, child_type in TreeWalker.iterate_children_with_type(decorator_node, self.analyzer.get_node_type):
            if child_type == "identifier":
                # Simple decorator: Entity (without @)
                return self.analyzer.get_text(child)
            elif child_type == "call_expression":
                # Decorator with arguments: decorator(args) (without @)
                # Get the full text to preserve complex argument structures
                return self.analyzer.get_text(child)
            elif child_type == "member_expression":
                # Decorator like module.decorator (without @)
                return self.analyzer.get_text(child)
        return None

    def _extract_generic_with_constraint(self, type_param_node: Node) -> str:
        """
        Extract generic type parameter with optional constraint.

        Args:
            type_param_node: AST node representing a type_parameter

        Returns:
            String representation of generic (e.g., "T" or "T extends BaseType")
        """
        param_name = None
        constraint = None

        for child, child_type in TreeWalker.iterate_children_with_type(type_param_node, self.analyzer.get_node_type):
            if child_type == "type_identifier":
                param_name = self.analyzer.get_text(child)
            elif child_type == "constraint":
                # Extract the constraint type (what follows "extends")
                # The constraint node contains the actual type, not "extends" keyword
                # For complex types (intersections, unions), get the full text
                # Get the first non-keyword child (could be intersection_type, union_type, etc.)
                for constraint_child, constraint_child_type in TreeWalker.iterate_children_with_type(child, self.analyzer.get_node_type):
                    # Skip the "extends" keyword node if present
                    if constraint_child_type not in {"extends"}:
                        constraint = self.analyzer.get_text(constraint_child)
                        break

        if param_name:
            if constraint:
                return f"{param_name} extends {constraint}"
            return param_name
        return self.analyzer.get_text(type_param_node)

    def _extract_field(
        self,
        field_node: Node,
        siblings: List[Node],
        idx: int
    ) -> Optional[FieldInfo]:
        """
        Extract field information with TypeScript-specific features (access modifiers).
        Handles: access modifiers, static, readonly, optional, and decorators.

        Args:
            field_node: AST node representing a field
            siblings: List of sibling nodes for documentation
            idx: Index in siblings list

        Returns:
            TypeScriptFieldInfo object with all modifiers
        """
        field_name = None
        field_type = None
        access_modifier = None
        is_readonly = False
        is_static = False
        is_optional = False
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
                access_modifier = self._extract_access_modifier(child)
            elif child_type == "readonly":
                is_readonly = True
            elif child_type == "static":
                is_static = True
            elif child_type == "?":
                # Optional property marker
                is_optional = True
            elif child_type == "decorator":
                # Some decorators may be children
                decorator_text = self._extract_decorator_from_field(child)
                if decorator_text:
                    attributes.append(decorator_text)

        # Build access string with all modifiers in proper order
        # Order: access_modifier [static] [readonly]
        access_parts = []
        if access_modifier is None:
            access_modifier = "public"
        access_parts.append(access_modifier)

        if is_static:
            access_parts.append("static")
        if is_readonly:
            access_parts.append("readonly")

        access = " ".join(access_parts)

        if field_name:
            # Try to create TypeScriptFieldInfo if available
            try:
                return TypeScriptFieldInfo(
                    name=field_name,
                    type=field_type,
                    access=access,
                    doc=doc,
                    attributes=attributes if attributes else None,
                    is_readonly=is_readonly,
                    is_optional=is_optional,
                    type_ast=None  # Add explicit None for optional parameter
                )
            except (NameError, TypeError):
                # Fall back to base FieldInfo if TypeScriptFieldInfo not available
                return FieldInfo(
                    name=field_name,
                    type=field_type,
                    access=access,
                    doc=doc,
                    attributes=attributes if attributes else None
                )
        return None

    def _extract_decorator_from_field(self, decorator_node: Node) -> Optional[str]:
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

    def _extract_field_type(self, type_annotation_node: Node) -> Optional[str]:
        """
        Extract field type from type_annotation node.
        Uses type extractor for complex types when available.
        """
        # Try using type extractor for full type AST
        if hasattr(self.analyzer, 'type_extractor'):
            type_ast = self.analyzer.type_extractor.extract_type_annotation(type_annotation_node)
            if type_ast:
                return self._type_dict_to_string(type_ast)

        # Fallback to text extraction
        type_children = self.analyzer.get_node_children(type_annotation_node)
        if type_children and len(type_children) > 1:
            return self.analyzer.get_text(type_children[1])
        return None

    def _type_dict_to_string(self, type_dict: Dict[str, Any]) -> str:
        """
        Convert a type dictionary AST to a string representation.

        Args:
            type_dict: Type AST dictionary from TypeScriptTypeExtractor

        Returns:
            String representation of the type
        """
        if not type_dict:
            return "unknown"

        type_kind = type_dict.get("type", "unknown")

        # Reference types: MyType, IUser
        if type_kind == "reference":
            return str(type_dict.get("name", "unknown"))

        # Nested reference: Module.Type
        elif type_kind == "nested_reference":
            return str(type_dict.get("name", "unknown"))

        # Predefined types: string, number, boolean
        elif type_kind == "predefined":
            return str(type_dict.get("name", "unknown"))

        # Generic types: Array<T>, Promise<string>
        elif type_kind == "generic":
            name = type_dict.get("name", "unknown")
            type_args = type_dict.get("typeArguments", [])
            if type_args:
                args_str = ", ".join(self._type_dict_to_string(arg) for arg in type_args)
                return f"{name}<{args_str}>"
            return str(name)

        # Union types: Type1 | Type2
        elif type_kind == "union":
            types = type_dict.get("types", [])
            types_str = " | ".join(self._type_dict_to_string(t) for t in types)
            return types_str

        # Intersection types: Type1 & Type2
        elif type_kind == "intersection":
            types = type_dict.get("types", [])
            types_str = " & ".join(self._type_dict_to_string(t) for t in types)
            return types_str

        # Array types: Type[]
        elif type_kind == "array":
            element_type = type_dict.get("elementType")
            if element_type:
                return f"{self._type_dict_to_string(element_type)}[]"
            return "unknown[]"

        # Tuple types: [Type1, Type2, ...Type3]
        elif type_kind == "tuple":
            elements = type_dict.get("elements", [])
            elem_strs = []
            for elem in elements:
                elem_type = elem.get("type", {})
                elem_kind = elem.get("kind", "required")
                type_str = self._type_dict_to_string(elem_type)
                if elem_kind == "optional":
                    type_str += "?"
                elif elem_kind == "rest":
                    type_str = f"...{type_str}"
                elem_strs.append(type_str)
            return f"[{', '.join(elem_strs)}]"

        # Function types: (args) => ReturnType
        elif type_kind == "function":
            params = type_dict.get("parameters", [])
            return_type = type_dict.get("returnType")
            params_str = ", ".join(
                f"{p['name']}: {self._type_dict_to_string(p.get('type', {}))}"
                if p.get('type') else p['name']
                for p in params
            )
            ret_str = self._type_dict_to_string(return_type) if return_type else "void"
            return f"({params_str}) => {ret_str}"

        # Keyof type: keyof T
        elif type_kind == "keyof":
            target = type_dict.get("target")
            if target:
                return f"keyof {self._type_dict_to_string(target)}"
            return "keyof unknown"

        # Lookup type: T[K]
        elif type_kind == "lookup":
            obj = type_dict.get("object")
            index = type_dict.get("index")
            if obj and index:
                obj_str = self._type_dict_to_string(obj)
                index_str = self._type_dict_to_string(index)
                return f"{obj_str}[{index_str}]"
            return "unknown[unknown]"

        # Readonly type: readonly Type
        elif type_kind == "readonly":
            inner = type_dict.get("innerType")
            if inner:
                return f"readonly {self._type_dict_to_string(inner)}"
            return "readonly unknown"

        # Literal types: "string", 42, true
        elif type_kind == "literal":
            return str(type_dict.get("value", "unknown"))

        # Typeof: typeof value
        elif type_kind == "typeof":
            return f"typeof {str(type_dict.get('value', 'unknown'))}"

        # Fallback: return name or unknown
        return str(type_dict.get("name", "unknown"))

    def _extract_access_modifier(self, accessibility_node: Node) -> Optional[str]:
        """Extract access modifier (public, private, protected) from accessibility_modifier node."""
        for modifier_child in self.analyzer.get_node_children(accessibility_node):
            modifier_text = self.analyzer.get_text(modifier_child).strip()
            if modifier_text in ("public", "private", "protected"):
                return modifier_text
        return None


class TypeScriptAnalyzer(JavaScriptAnalyzer):
    """
    Analyzer for TypeScript source files.
    Extends JavaScriptAnalyzer since TypeScript is a superset of JavaScript.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize the TypeScript analyzer with type extractor."""
        super().__init__(*args, **kwargs)
        self._type_extractor: Optional[TypeScriptTypeExtractor] = None

    @property
    def type_extractor(self) -> TypeScriptTypeExtractor:
        """Lazy-loaded type extractor instance."""
        if self._type_extractor is None:
            self._type_extractor = TypeScriptTypeExtractor(self)
        return self._type_extractor

    def get_language(self) -> str:
        return "typescript"

    def get_class_node_types(self) -> List[str]:
        """Get TypeScript class node types including interfaces and abstract classes."""
        return ["class_declaration", "interface_declaration", "abstract_class_declaration"]

    def extract_class_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> Optional[ClassInfo]:
        """
        Extract class information from a class declaration node.
        Uses builder pattern with TypeScript-specific features (generics, type parameters).
        """
        # Use TypeScript-specific builder to extract class info with parameter property extraction
        builder = TypeScriptClassInfoBuilder(self).with_config(TYPESCRIPT_CLASS_CONFIG)
        result: Optional[ClassInfo] = builder.extract(
            node, siblings, idx,
            post_process_method=self._extract_constructor_parameter_properties
        )
        return result

    def _extract_constructor_parameter_properties(
        self,
        method: FunctionInfo,
        fields: List[FieldInfo],
        method_node: Node
    ) -> None:
        """
        Extract parameter properties from a constructor.

        In TypeScript, constructor parameters with access modifiers (public, private, protected)
        or readonly automatically create and initialize class fields.

        Args:
            method: The extracted method info (FunctionInfo)
            fields: List of fields to append to
            method_node: The AST node for the method
        """
        from code_analysis.language_models.typescript_models import TypeScriptFieldInfo

        # Only process constructors
        if method.name != "constructor":
            return

        # Find the formal_parameters node
        params_node = None
        for child in self.get_node_children(method_node):
            if self.get_node_type(child) == "formal_parameters":
                params_node = child
                break

        if not params_node:
            return

        # Extract parameter properties
        for param in self.get_node_children(params_node):
            param_type = self.get_node_type(param)

            # Handle required_parameter and optional_parameter nodes
            if param_type in ("required_parameter", "optional_parameter"):
                param_name = None
                param_type_annotation = None
                has_access_modifier = False
                is_readonly = False
                access_modifier = None

                # Check for access modifiers (public, private, protected) and readonly
                for child in self.get_node_children(param):
                    child_type = self.get_node_type(child)

                    if child_type == "accessibility_modifier":
                        # Extract the actual modifier text (public, private, protected)
                        access_modifier = self.get_text(child)
                        has_access_modifier = True
                    elif child_type == "readonly":
                        is_readonly = True
                        has_access_modifier = True  # readonly also creates a field
                    elif child_type == "identifier":
                        param_name = self.get_text(child)
                    elif child_type == "type_annotation":
                        # Extract type from type_annotation
                        type_children = self.get_node_children(child)
                        if type_children and len(type_children) > 1:
                            param_type_annotation = self.get_text(type_children[1])

                # If this parameter has an access modifier or readonly, add it as a field
                if has_access_modifier and param_name:
                    field = TypeScriptFieldInfo(
                        name=param_name,
                        type=param_type_annotation,
                        is_readonly=is_readonly,
                        access=access_modifier,
                        type_ast=None
                    )
                    fields.append(field)

    def extract_function_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> FunctionInfo:
        """
        Extract function information from a function declaration node.
        Extends JavaScript function extraction to handle TypeScript-specific features.
        Handles: abstract, override, readonly, static, async, and access modifiers.
        """
        func_info = super().extract_function_info(node, siblings, idx)

        # Check node type to determine if it's an abstract method
        node_type = self.get_node_type(node)
        is_abstract = node_type in ("abstract_method_signature", "method_signature")
        is_override = False
        is_static = False
        is_readonly = False
        # Preserve existing attributes from parent class (e.g., getter, setter, method)
        attributes: List[str] = list(func_info.attributes) if func_info.attributes else []
        access_modifier = None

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

            # Check for override modifier (TypeScript 4.3+)
            # Tree-sitter wraps this in an override_modifier node
            elif child_type == "override_modifier":
                is_override = True
            elif child_type == "override":
                is_override = True

            # Check for static modifier
            elif child_type == "static":
                is_static = True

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
                        access_modifier = modifier_text
                        break

            # Check for readonly modifier (getter accessors)
            elif child_type == "readonly":
                is_readonly = True

        # Build access string with all modifiers in proper order
        # Order: access_modifier [static] [readonly] [override] [async]
        access_parts = []

        # Default to public if no access modifier specified
        if access_modifier is None:
            access_modifier = "public"
        access_parts.append(access_modifier)

        if is_static:
            access_parts.append("static")
        if is_readonly:
            access_parts.append("readonly")
        if is_override:
            access_parts.append("override")

        func_info.access = " ".join(access_parts)

        # Set the abstract flag
        func_info.is_abstract = is_abstract

        # Set the override flag if using new TypeScript models
        if isinstance(func_info, TypeScriptMethodInfo):
            func_info.is_override = is_override
            func_info.is_readonly = is_readonly

        # Set attributes (includes getter/setter from parent + TypeScript decorators)
        func_info.attributes = attributes if attributes else None

        return func_info

    def _extract_decorator_text(self, decorator_node: Node) -> Optional[str]:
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

    def get_parameters(self, node: Node) -> List[Any]:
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

    def extract_dependencies(self) -> List[str]:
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

    def _convert_type_ast_to_string(self, type_dict: Dict[str, Any]) -> str:
        """
        Convert a type dictionary AST to a string representation.
        This is a wrapper that uses the builder's method if available.

        Args:
            type_dict: Type AST dictionary from TypeScriptTypeExtractor

        Returns:
            String representation of the type
        """
        # Create a temporary builder instance to use its conversion method
        builder = TypeScriptClassInfoBuilder(self)
        return builder._type_dict_to_string(type_dict)
    def extract_interfaces(self, root_node: Node) -> List[InterfaceInfo]:
        """
        Extract all interface declarations from TypeScript AST.

        Traverses the AST to find interface_declaration nodes and extracts complete
        interface information including name, generic type parameters, extends clauses,
        method signatures, property signatures, index signatures, and call signatures.

        TypeScript interfaces support:
        - Generic type parameters: interface Foo<T, U> { ... }
        - Inheritance: interface Bar extends Foo, Baz { ... }
        - Method signatures: method(param: Type): ReturnType
        - Property declarations: prop: Type | prop?: Type
        - Index signatures: [key: string]: any
        - Call signatures: (param: Type): ReturnType
        - Construct signatures: new (param: Type): Instance

        Args:
            root_node: Root AST node to start traversal from. Typically the module/file
                root node returned by Tree-sitter parser after parsing TypeScript source.

        Returns:
            List of InterfaceInfo objects, one per interface found. Returns empty
            list if no interfaces present. List is ordered by appearance in source code.

        Example:
            >>> code = '''
            ... interface IRepository<T extends BaseEntity> {
            ...   findById(id: string): Promise<T | null>;
            ...   save(entity: T): Promise<void>;
            ...   readonly count: number;
            ... }
            ... '''
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> interfaces = analyzer.extract_interfaces(analyzer.ast)
            >>> iface = interfaces[0]
            >>> print(f"{iface.name}: {len(iface.method_signatures)} methods")
            'IRepository: 2 methods'
            >>> print(iface.type_parameters[0].name)
            'T'

        Note:
            - Exported interfaces (export interface Foo) are handled normally
            - Generic constraints (T extends Base) preserved in type_parameters
            - Method overloads captured as separate method signatures
            - Optional properties (prop?: Type) flagged in TypeScriptFieldInfo
            - Nested interfaces in namespaces handled by extract_namespaces()
        """
        interfaces = []

        for node in self.get_node_children(root_node):
            node_type = self.get_node_type(node)

            if node_type == "interface_declaration":
                interface_info = self._extract_interface_info(node)
                if interface_info:
                    interfaces.append(interface_info)

        return interfaces

    def _extract_interface_info(self, node: Node) -> Optional[InterfaceInfo]:
        """
        Extract detailed information from an interface declaration node.

        Args:
            node: The interface_declaration AST node

        Returns:
            InterfaceInfo object with interface details
        """
        interface_name = None
        type_parameters: List[TypeParameter] = []
        extends_list: List[str] = []
        method_signatures: List[TypeScriptMethodInfo] = []
        property_signatures: List[TypeScriptFieldInfo] = []
        index_signatures: List[Dict[str, Any]] = []
        call_signatures: List[Dict[str, Any]] = []

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            # Extract interface name
            if child_type == "type_identifier":
                interface_name = self.get_text(child)

            # Extract type parameters (generics)
            elif child_type == "type_parameters":
                type_parameters = self._extract_type_parameters(child)

            # Extract extends clause
            elif child_type == "extends_type_clause":
                extends_list = self._extract_interface_extends(child)

            # Extract interface body
            elif child_type in ("interface_body", "object_type"):
                body_children = self.get_node_children(child)
                for body_child in body_children:
                    body_child_type = self.get_node_type(body_child)

                    # Method signatures
                    if body_child_type == "method_signature":
                        method_sig = self._extract_method_signature(body_child)
                        if method_sig:
                            method_signatures.append(method_sig)

                    # Property signatures
                    elif body_child_type == "property_signature":
                        prop_sig = self._extract_property_signature(body_child)
                        if prop_sig:
                            property_signatures.append(prop_sig)

                    # Index signatures
                    elif body_child_type == "index_signature":
                        index_sig = self._extract_index_signature(body_child)
                        if index_sig:
                            index_signatures.append(index_sig)

                    # Call signatures
                    elif body_child_type == "call_signature":
                        call_sig = self._extract_call_signature(body_child)
                        if call_sig:
                            call_signatures.append(call_sig)

                    # Construct signatures (new (...): Type)
                    elif body_child_type == "construct_signature":
                        construct_sig = self._extract_construct_signature(body_child)
                        if construct_sig:
                            index_signatures.append({"type": "construct", **construct_sig})

        if interface_name:
            return InterfaceInfo(
                name=interface_name,
                type_parameters=type_parameters,
                extends=extends_list,
                method_signatures=method_signatures,
                property_signatures=property_signatures,
                index_signatures=index_signatures,
                call_signatures=call_signatures,
                namespace=None,  # Add explicit None for optional parameter
                documentation=None  # Add explicit None for optional parameter
            )

        return None

    def _extract_type_parameters(self, type_params_node: Node) -> List[TypeParameter]:
        """
        Extract generic type parameters from type_parameters node.

        Parses TypeScript generic type parameter declarations including parameter name,
        optional constraint (extends clause), and optional default type. Handles complex
        constraints like unions, intersections, and nested generics.

        Supported patterns:
        - Simple: <T>
        - Constrained: <T extends BaseType>
        - With default: <T = DefaultType>
        - Complex: <T extends U | V = W>
        - Multiple: <T, U extends T, V = any>

        Args:
            type_params_node: AST node of type "type_parameters" containing one or more
                type_parameter children. Typically found in class_declaration,
                interface_declaration, or function_declaration nodes.

        Returns:
            List of TypeParameter objects with name, constraint, and default fields.
            Returns empty list if node contains no valid type parameters.

        Example:
            >>> code = 'class Box<T extends Serializable = JsonSerializable> {}'
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> class_node = analyzer.ast.root_node.child(0)
            >>> type_params_node = find_type_parameters_node(class_node)
            >>> params = analyzer._extract_type_parameters(type_params_node)
            >>> param = params[0]
            >>> param.name
            'T'
            >>> param.constraint['text']
            'Serializable'
            >>> param.default['text']
            'JsonSerializable'

        Note:
            Constraints and defaults stored as dicts with 'type' and 'text' keys.
            'type' indicates AST node type, 'text' contains source representation.
            Handles complex constraint types: union_type, intersection_type, generic_type.
        """
        type_params = []

        for param_node in self.get_node_children(type_params_node):
            if self.get_node_type(param_node) == "type_parameter":
                param_name = None
                constraint = None
                default = None

                for child in self.get_node_children(param_node):
                    child_type = self.get_node_type(child)

                    if child_type == "type_identifier":
                        param_name = self.get_text(child)
                    elif child_type == "constraint":
                        constraint_children = self.get_node_children(child)
                        if constraint_children:
                            for constraint_child in constraint_children:
                                if self.get_node_type(constraint_child) not in {"extends"}:
                                    constraint = {
                                        "type": self.get_node_type(constraint_child),
                                        "text": self.get_text(constraint_child)
                                    }
                                    break
                    elif child_type == "default_type":
                        default_children = self.get_node_children(child)
                        if default_children:
                            default = {
                                "type": self.get_node_type(default_children[0]),
                                "text": self.get_text(default_children[0])
                            }

                if param_name:
                    type_params.append(TypeParameter(
                        name=param_name,
                        constraint=constraint,
                        default=default
                    ))

        return type_params

    def _extract_interface_extends(self, extends_clause: Node) -> List[str]:
        """Extract interface names from extends clause."""
        extends_list = []

        for child in self.get_node_children(extends_clause):
            child_type = self.get_node_type(child)

            if child_type in {"type_identifier", "identifier"}:
                extends_list.append(self.get_text(child))
            elif child_type == "generic_type":
                extends_list.append(self.get_text(child))

        return extends_list

    def _extract_method_signature(self, method_node: Node) -> Optional[TypeScriptMethodInfo]:
        """
        Extract method signature from interface declaration.

        Parses method signatures in interfaces (declarations without implementations)
        including method name, parameters with types, and return type annotation.
        Method signatures define the contract that implementing classes must fulfill.

        Args:
            method_node: AST node of type "method_signature" from within an
                interface_body. Contains property_identifier, formal_parameters,
                and optional type_annotation children.

        Returns:
            TypeScriptMethodInfo object with signature details, or None if method
            name cannot be extracted. Info includes:
            - name: Method name
            - signature: Full method signature string
            - parameters: List of typed parameters
            - return_type: Return type annotation (if present)
            - is_abstract: Always True for interface methods

        Example:
            >>> code = '''
            ... interface IService {
            ...   fetchData(id: string, options?: RequestOptions): Promise<Data>;
            ... }
            ... '''
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> iface = analyzer.extract_interfaces(analyzer.ast)[0]
            >>> method = iface.method_signatures[0]
            >>> method.name
            'fetchData'
            >>> method.return_type
            'Promise<Data>'
            >>> len(method.parameters)
            2

        Note:
            Interface method signatures have no implementation (no body).
            All interface methods treated as abstract (is_abstract=True).
            Optional parameters indicated by '?' in AST and parameter.optional flag.
        """
        method_name = None
        return_type = None
        parameters = []

        for child in self.get_node_children(method_node):
            child_type = self.get_node_type(child)

            if child_type in {"property_identifier", "identifier"}:
                method_name = self.get_text(child)
            elif child_type == "formal_parameters":
                parameters = self._extract_parameters_from_node(child)
            elif child_type == "type_annotation":
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    return_type = self.get_text(type_children[1])

        if method_name:
            params_str = ", ".join([
                f"{p.name}{': ' + p.type if p.type else ''}"
                for p in parameters
            ])
            signature = f"{method_name}({params_str})"
            if return_type:
                signature += f": {return_type}"

            return TypeScriptMethodInfo(
                name=method_name,
                signature=signature,
                doc=None,
                metrics=None,
                parameters=parameters,
                return_type=return_type,
                is_abstract=True,
                return_type_ast=None  # Add explicit None for optional parameter
            )

        return None

    def _extract_property_signature(self, property_node: Node) -> Optional[TypeScriptFieldInfo]:
        """
        Extract property signature from interface declaration.

        Parses property signatures in interfaces including property name, type annotation,
        readonly modifier, and optional marker. Properties define data members that
        implementing classes or objects must provide.

        Args:
            property_node: AST node of type "property_signature" from within an
                interface_body. May contain property_identifier, '?', 'readonly',
                and type_annotation children.

        Returns:
            TypeScriptFieldInfo object with property details, or None if property
            name cannot be extracted. Info includes:
            - name: Property name
            - type: Type annotation string
            - is_readonly: True if readonly modifier present
            - is_optional: True if '?' marker present

        Example:
            >>> code = '''
            ... interface IUser {
            ...   readonly id: string;
            ...   name: string;
            ...   age?: number;
            ... }
            ... '''
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> iface = analyzer.extract_interfaces(analyzer.ast)[0]
            >>> props = iface.property_signatures
            >>> props[0].name, props[0].is_readonly
            ('id', True)
            >>> props[2].is_optional
            True

        Note:
            Readonly properties cannot be reassigned after initialization.
            Optional properties may be undefined (age?: number allows undefined).
            Type annotation extracted as string, not parsed into type AST.
        """
        property_name = None
        property_type = None
        is_optional = False
        is_readonly = False

        for child in self.get_node_children(property_node):
            child_type = self.get_node_type(child)

            if child_type in {"property_identifier", "identifier"}:
                property_name = self.get_text(child)
            elif child_type == "?":
                is_optional = True
            elif child_type == "readonly":
                is_readonly = True
            elif child_type == "type_annotation":
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    property_type = self.get_text(type_children[1])

        if property_name:
            return TypeScriptFieldInfo(
                name=property_name,
                type=property_type,
                is_readonly=is_readonly,
                is_optional=is_optional,
                type_ast=None  # Add explicit None for optional parameter
            )

        return None

    def _extract_index_signature(self, index_node: Node) -> Optional[Dict[str, Any]]:
        """
        Extract index signature from interface or type.

        Parses index signatures that define dynamic property access patterns.
        Index signatures allow objects to have arbitrary properties of a specific type,
        enabling dictionary-like or map-like structures.

        Common patterns:
        - String index: [key: string]: ValueType
        - Number index: [index: number]: ElementType
        - Generic: [K in keyof T]: T[K]

        Args:
            index_node: AST node of type "index_signature" from interface_body
                or type literal. Contains '[', identifier (key name), type annotation
                (key type), ']', and type_annotation (value type).

        Returns:
            Dictionary with 'key' and 'value' fields, or None if signature malformed:
            - key: Dict with 'name' (identifier) and 'type' (key type)
            - value: String representation of value type

            Example: {
                'key': {'name': 'key', 'type': 'string'},
                'value': 'User'
            }

        Example:
            >>> code = '''
            ... interface IUserMap {
            ...   [userId: string]: User;
            ... }
            ... '''
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> iface = analyzer.extract_interfaces(analyzer.ast)[0]
            >>> idx_sig = iface.index_signatures[0]
            >>> idx_sig['key']['type']
            'string'
            >>> idx_sig['value']
            'User'

        Note:
            Index signatures enable dynamic property access: userMap[dynamicKey].
            String index signature implies any property name is valid.
            Number index signature used for array-like structures.
        """
        key_name = None
        key_type = None
        value_type = None
        found_bracket = False

        children = list(self.get_node_children(index_node))

        for _, child in enumerate(children):
            child_type = self.get_node_type(child)

            # Start of bracket
            if child_type == "[":
                found_bracket = True

            # Key name (identifier after '[')
            elif found_bracket and child_type == "identifier" and key_name is None:
                key_name = self.get_text(child)

            # Key type (predefined_type or type_identifier after key name)
            elif found_bracket and key_name and child_type in ("predefined_type", "type_identifier"):
                key_type = self.get_text(child)

            # End of bracket
            elif child_type == "]":
                found_bracket = False

            # Value type annotation (after ']')
            elif not found_bracket and child_type == "type_annotation":
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    value_type = self.get_text(type_children[1])

        if key_name:
            return {
                "key": {"name": key_name, "type": key_type},
                "value": value_type
            }

        return None

    def _extract_call_signature(self, call_node) -> Optional[Dict[str, Any]]:
        """Extract call signature ((args): ReturnType)."""
        parameters = []
        return_type = None

        for child in self.get_node_children(call_node):
            child_type = self.get_node_type(child)

            if child_type == "formal_parameters":
                parameters = self._extract_parameters_from_node(child)
            elif child_type == "type_annotation":
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    return_type = self.get_text(type_children[1])

        return {
            "parameters": [{"name": p.name, "type": p.type} for p in parameters],
            "return_type": return_type
        }

    def _extract_construct_signature(self, construct_node) -> Optional[Dict[str, Any]]:
        """Extract construct signature (new (...): Type)."""
        parameters = []
        return_type = None

        for child in self.get_node_children(construct_node):
            child_type = self.get_node_type(child)

            if child_type == "formal_parameters":
                parameters = self._extract_parameters_from_node(child)
            elif child_type == "type_annotation":
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    return_type = self.get_text(type_children[1])

        return {
            "parameters": [{"name": p.name, "type": p.type} for p in parameters],
            "return_type": return_type
        }

    def _extract_parameters_from_node(self, params_node) -> list:
        """Extract parameters from a formal_parameters node."""
        return self.get_parameters(params_node)

    def extract_namespaces(self, root_node: Node, parent_namespace: Optional[str] = None) -> List[NamespaceInfo]:
        """
        Extract namespace declarations from TypeScript code with nesting support.

        Traverses the AST to find namespace/module declarations and recursively extracts
        their contents including classes, interfaces, functions, and nested namespaces.
        Builds hierarchical namespace paths for proper scoping.

        TypeScript namespaces (formerly called "internal modules") organize code into
        logical groups and prevent global namespace pollution. They can contain:
        - Classes and interfaces
        - Functions and variables
        - Nested namespaces
        - Exported and non-exported members

        Args:
            root_node: Root AST node to traverse. Typically module root.
            parent_namespace: Optional parent namespace path for nested namespaces.
                Used to build full qualified names like "Company.Product.Feature".

        Returns:
            List of NamespaceInfo objects representing top-level and nested namespaces.
            Each NamespaceInfo contains extracted classes, interfaces, functions, and
            child namespaces. Returns empty list if no namespaces found.

        Example:
            >>> code = '''
            ... namespace Company {
            ...   export interface IProduct { id: string; }
            ...   export class ProductService {
            ...     getProduct(id: string): IProduct { ... }
            ...   }
            ...   export namespace Utils {
            ...     export function validate(id: string): boolean { ... }
            ...   }
            ... }
            ... '''
            >>> analyzer = TypeScriptAnalyzer("file.ts", code)
            >>> namespaces = analyzer.extract_namespaces(analyzer.ast)
            >>> ns = namespaces[0]
            >>> print(f"{ns.name}: {len(ns.interfaces)} interfaces, {len(ns.classes)} classes")
            'Company: 1 interfaces, 1 classes'
            >>> print(ns.nested_namespaces[0].name)
            'Utils'

        Note:
            - Handles both "namespace" and "module" keywords (module is deprecated)
            - Builds fully qualified names: nested "Utils" becomes "Company.Utils"
            - Processes exported members (export namespace, export class, etc.)
            - Tree-sitter may use "internal_module" node type for namespaces
            - Recursively processes nested namespaces to arbitrary depth
        """
        namespaces = []

        for node in self.get_node_children(root_node):
            node_type = self.get_node_type(node)

            # Handle internal_module (tree-sitter TypeScript parser)
            if node_type in ["namespace_declaration", "module_declaration", "internal_module"]:
                namespace_info = self._extract_namespace_info(node, parent_namespace)
                if namespace_info:
                    namespaces.append(namespace_info)
            # Also check expression_statement which may contain internal_module
            elif node_type == "expression_statement":
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "internal_module":
                        namespace_info = self._extract_namespace_info(child, parent_namespace)
                        if namespace_info:
                            namespaces.append(namespace_info)

        return namespaces

    def _extract_namespace_info(self, node, parent_namespace: Optional[str] = None) -> Optional[NamespaceInfo]:
        """
        Extract detailed information from a namespace declaration node.

        Args:
            node: The namespace_declaration AST node
            parent_namespace: Parent namespace path

        Returns:
            NamespaceInfo object with namespace details
        """
        namespace_name = None
        classes: List[TypeScriptClassInfo] = []
        interfaces: List[InterfaceInfo] = []
        functions: List[TypeScriptMethodInfo] = []
        nested_namespaces: List[NamespaceInfo] = []

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            if child_type == "identifier":
                namespace_name = self.get_text(child)

            elif child_type in ["statement_block", "namespace_block"]:
                full_namespace = namespace_name
                if parent_namespace:
                    full_namespace = f"{parent_namespace}.{namespace_name}"

                body_children = self.get_node_children(child)

                for body_child in body_children:
                    body_child_type = self.get_node_type(body_child)

                    # Handle export statements that wrap declarations
                    if body_child_type == "export_statement":
                        # Extract the actual declaration from the export
                        for export_child in self.get_node_children(body_child):
                            export_child_type = self.get_node_type(export_child)

                            if export_child_type in ["class_declaration", "abstract_class_declaration"]:
                                class_info = self.extract_class_info(export_child, body_children, 0)
                                if class_info:
                                    ts_class = self._convert_to_typescript_class(class_info, full_namespace)
                                    classes.append(ts_class)

                            elif export_child_type == "interface_declaration":
                                interface_info = self._extract_interface_info(export_child)
                                if interface_info:
                                    interface_info.namespace = full_namespace
                                    interfaces.append(interface_info)

                            elif export_child_type == "function_declaration":
                                func_info = self.extract_function_info(export_child, body_children, 0)
                                if func_info:
                                    ts_func = self._convert_to_typescript_method(func_info)
                                    functions.append(ts_func)

                            elif export_child_type == "internal_module":
                                nested_ns = self._extract_namespace_info(export_child, full_namespace)
                                if nested_ns:
                                    nested_namespaces.append(nested_ns)

                    # Handle direct declarations (non-exported)
                    elif body_child_type in ["class_declaration", "abstract_class_declaration"]:
                        class_info = self.extract_class_info(body_child, body_children, 0)
                        if class_info:
                            ts_class = self._convert_to_typescript_class(class_info, full_namespace)
                            classes.append(ts_class)

                    elif body_child_type == "interface_declaration":
                        interface_info = self._extract_interface_info(body_child)
                        if interface_info:
                            interface_info.namespace = full_namespace
                            interfaces.append(interface_info)

                    elif body_child_type == "function_declaration":
                        func_info = self.extract_function_info(body_child, body_children, 0)
                        if func_info:
                            ts_func = self._convert_to_typescript_method(func_info)
                            functions.append(ts_func)

                    elif body_child_type in ["namespace_declaration", "module_declaration", "internal_module"]:
                        nested_ns = self._extract_namespace_info(body_child, full_namespace)
                        if nested_ns:
                            nested_namespaces.append(nested_ns)

        if namespace_name:
            return NamespaceInfo(
                name=namespace_name,
                classes=classes,
                interfaces=interfaces,
                functions=functions,
                nested_namespaces=nested_namespaces,
                parent_namespace=parent_namespace,
                documentation=None  # Add explicit None for optional parameter
            )

        return None

    def extract_classes_with_implements(self, root_node) -> List[TypeScriptClassInfo]:
        """
        Extract classes with implements clause (interface implementation).

        Args:
            root_node: The root AST node to traverse

        Returns:
            List of TypeScriptClassInfo objects with implements field populated
        """
        classes = []

        for node in self.get_node_children(root_node):
            node_type = self.get_node_type(node)

            if node_type in ["class_declaration", "abstract_class_declaration"]:
                class_info = self.extract_class_info(node, [], 0)

                if class_info:
                    implements_list = self._extract_implements_clause(node)
                    ts_class = self._convert_to_typescript_class(class_info)
                    ts_class.implements = implements_list
                    classes.append(ts_class)

        return classes

    def _extract_implements_clause(self, class_node) -> List[str]:
        """Extract implemented interfaces from class declaration."""
        implements_list = []

        for child in self.get_node_children(class_node):
            child_type = self.get_node_type(child)

            if child_type == "class_heritage":
                for heritage_child in self.get_node_children(child):
                    if self.get_node_type(heritage_child) == "implements_clause":
                        for impl_child in self.get_node_children(heritage_child):
                            impl_type = self.get_node_type(impl_child)

                            if impl_type in {"type_identifier", "identifier"}:
                                implements_list.append(self.get_text(impl_child))
                            elif impl_type == "generic_type":
                                implements_list.append(self.get_text(impl_child))

        return implements_list

    def _convert_to_typescript_class(self, class_info: ClassInfo, namespace: Optional[str] = None) -> TypeScriptClassInfo:
        """Convert ClassInfo to TypeScriptClassInfo."""
        if isinstance(class_info, TypeScriptClassInfo):
            if namespace:
                class_info.namespace = namespace
            return class_info

        return TypeScriptClassInfo(
            name=class_info.name,
            doc=class_info.doc,
            methods=[self._convert_to_typescript_method(m) for m in class_info.methods],
            fields=[self._convert_to_typescript_field(f) for f in (class_info.fields or [])],
            bases=class_info.bases,
            namespace=namespace,
            kind=class_info.kind,
            attributes=class_info.attributes,
            access=class_info.access,
            is_abstract=class_info.is_abstract,
            is_static=class_info.is_static,
            generics=class_info.generics
        )

    def _convert_to_typescript_method(self, func_info: FunctionInfo) -> TypeScriptMethodInfo:
        """Convert FunctionInfo to TypeScriptMethodInfo."""
        if isinstance(func_info, TypeScriptMethodInfo):
            return func_info

        return TypeScriptMethodInfo(**func_info.model_dump())

    def _convert_to_typescript_field(self, field_info: FieldInfo) -> TypeScriptFieldInfo:
        """Convert FieldInfo to TypeScriptFieldInfo."""
        if isinstance(field_info, TypeScriptFieldInfo):
            return field_info

        return TypeScriptFieldInfo(**field_info.model_dump())
