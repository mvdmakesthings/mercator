"""
TypeScript type extraction utilities.

This module provides utilities for extracting complex TypeScript type information
from Tree-sitter AST nodes. It handles all TypeScript type forms including:
- Generics with constraints and defaults
- Union and intersection types
- Tuple types with optional and rest elements
- Mapped types
- Conditional types
- Index type queries (keyof)
- Lookup types (indexed access)
- Type predicates and assertions
- Function and constructor types
- Array and readonly types

The extracted type information is returned as dictionary AST representations
that can be stored in Pydantic models and serialized to JSON.
"""

from typing import Any, Dict, List, Optional

from code_analysis.ast_parser import ASTParser


class TypeScriptTypeExtractor:
    """
    Utility class for extracting TypeScript type information from AST nodes.

    This class provides methods to extract complete type ASTs from Tree-sitter
    nodes, handling all TypeScript type forms. The extracted types are returned
    as dictionary representations that preserve the full type structure.

    Usage:
        extractor = TypeScriptTypeExtractor(analyzer)
        type_ast = extractor.extract_type_annotation(type_annotation_node)
        type_params = extractor.extract_type_parameters(type_parameters_node)
    """

    def __init__(self, analyzer):
        """
        Initialize the type extractor.

        Args:
            analyzer: The TypeScriptAnalyzer instance (provides AST navigation methods)
        """
        self.analyzer = analyzer

    def extract_type_parameters(self, node) -> List[Dict[str, Any]]:
        """
        Extract generic type parameters from a type_parameters node.

        Handles:
        - Simple parameters: <T>
        - Constraints: <T extends Base>
        - Defaults: <T = DefaultType>
        - Multiple parameters: <T, K extends keyof T, V = string>

        Args:
            node: AST node of type 'type_parameters'

        Returns:
            List of TypeParameter dictionaries with keys:
            - name (str): Parameter name
            - constraint (Dict | None): Type constraint AST
            - default (Dict | None): Default type AST

        Example:
            >>> # Input: <T extends Base = DefaultType>
            >>> [{
            ...     "name": "T",
            ...     "constraint": {"type": "reference", "name": "Base"},
            ...     "default": {"type": "reference", "name": "DefaultType"}
            ... }]
        """
        from code_analysis.language_models.typescript_models import TypeParameter

        type_params = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type == "type_parameter":
                param_info = self._extract_single_type_parameter(child)
                if param_info:
                    type_params.append(param_info)

        return type_params

    def _extract_single_type_parameter(self, node) -> Optional[Dict[str, Any]]:
        """
        Extract a single type parameter from a type_parameter node.

        Args:
            node: AST node of type 'type_parameter'

        Returns:
            Dictionary with name, constraint, and default fields
        """
        param_name = None
        constraint_ast = None
        default_ast = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["type_identifier", "identifier"]:
                param_name = self.analyzer.get_text(child)
            elif child_type == "constraint":
                # Extract constraint type (what follows "extends")
                constraint_ast = self._extract_constraint(child)
            elif child_type == "default_type":
                # Extract default type (what follows "=")
                default_ast = self._extract_default_type(child)

        if param_name:
            return {
                "name": param_name,
                "constraint": constraint_ast,
                "default": default_ast
            }

        return None

    def _extract_constraint(self, node) -> Optional[Dict[str, Any]]:
        """
        Extract type constraint from a constraint node.

        Args:
            node: AST node of type 'constraint'

        Returns:
            Type AST dictionary representing the constraint
        """
        # The constraint node contains the type that the parameter extends
        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip the "extends" keyword if present
            if child_type not in ["extends"]:
                return self._extract_type(child)

        return None

    def _extract_default_type(self, node) -> Optional[Dict[str, Any]]:
        """
        Extract default type from a default_type node.

        Args:
            node: AST node of type 'default_type'

        Returns:
            Type AST dictionary representing the default type
        """
        # The default_type node contains the actual default type
        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip the "=" if present
            if child_type not in ["="]:
                return self._extract_type(child)

        return None

    def extract_type_annotation(self, node) -> Optional[Dict[str, Any]]:
        """
        Extract complete type AST from a type_annotation node.

        Handles all TypeScript type forms and returns a dictionary
        representation that preserves the full type structure.

        Args:
            node: AST node of type 'type_annotation'

        Returns:
            Dictionary representation of the type AST, or None if extraction fails

        Example:
            >>> # Input: `: Array<string | number>`
            >>> {
            ...     "type": "generic",
            ...     "name": "Array",
            ...     "typeArguments": [{
            ...         "type": "union",
            ...         "types": [
            ...             {"type": "predefined", "name": "string"},
            ...             {"type": "predefined", "name": "number"}
            ...         ]
            ...     }]
            ... }
        """
        # Skip the colon, get the actual type
        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip punctuation (colon)
            if child_type not in [":"]:
                return self._extract_type(child)

        return None

    def _extract_type(self, node) -> Dict[str, Any]:
        """
        Extract type information from any type node.

        This is the main dispatcher that routes to specific type extraction
        methods based on the node type.

        Args:
            node: Any type AST node

        Returns:
            Dictionary representation of the type
        """
        node_type = self.analyzer.get_node_type(node)

        # Union types: Type1 | Type2
        if node_type == "union_type":
            return self.extract_union_type(node)

        # Intersection types: Type1 & Type2
        elif node_type == "intersection_type":
            return self.extract_intersection_type(node)

        # Tuple types: [Type1, Type2, ...Type3]
        elif node_type == "tuple_type":
            return self.extract_tuple_type(node)

        # Mapped types: { [K in keyof T]: T[K] }
        elif node_type == "mapped_type_clause":
            return self.extract_mapped_type(node)

        # Conditional types: T extends U ? X : Y
        elif node_type == "conditional_type":
            return self.extract_conditional_type(node)

        # Index type query: keyof T
        elif node_type == "index_type_query":
            return self.extract_index_type_query(node)

        # Lookup type: T[K] or T['property']
        elif node_type == "lookup_type":
            return self.extract_lookup_type(node)

        # Type predicate: x is Type, asserts x is Type
        elif node_type == "type_predicate":
            return self.extract_type_predicate(node)

        # Generic type: Array<T>, Promise<string>
        elif node_type == "generic_type":
            return self._extract_generic_type(node)

        # Array type: Type[]
        elif node_type == "array_type":
            return self._extract_array_type(node)

        # Function type: (args) => ReturnType
        elif node_type == "function_type":
            return self._extract_function_type(node)

        # Constructor type: new (args) => InstanceType
        elif node_type == "constructor_type":
            return self._extract_constructor_type(node)

        # Readonly type: readonly Type
        elif node_type == "readonly_type":
            return self._extract_readonly_type(node)

        # Predefined types: string, number, boolean, etc.
        elif node_type == "predefined_type":
            return {"type": "predefined", "name": self.analyzer.get_text(node)}

        # Type identifiers: MyType, IUser
        elif node_type in ["type_identifier", "identifier"]:
            return {"type": "reference", "name": self.analyzer.get_text(node)}

        # Nested type identifier: Module.Type
        elif node_type == "nested_type_identifier":
            return {"type": "nested_reference", "name": self.analyzer.get_text(node)}

        # Object type: { prop: Type; method(): ReturnType }
        elif node_type == "object_type":
            return self._extract_object_type(node)

        # Parenthesized type: (Type)
        elif node_type == "parenthesized_type":
            return self._extract_parenthesized_type(node)

        # Literal types: "string", 42, true
        elif node_type in ["string", "number", "true", "false", "null"]:
            return {"type": "literal", "value": self.analyzer.get_text(node)}

        # Type query: typeof value
        elif node_type == "type_query":
            return self._extract_type_query(node)

        # Infer type: infer R
        elif node_type == "infer_type":
            return self._extract_infer_type(node)

        # Fallback: return raw text
        else:
            return {"type": "unknown", "name": self.analyzer.get_text(node), "node_type": node_type}

    def extract_union_type(self, node) -> Dict[str, Any]:
        """
        Handle Type1 | Type2 | Type3.

        Args:
            node: AST node of type 'union_type'

        Returns:
            Dictionary: {"type": "union", "types": [...]}
        """
        types = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip the pipe operator
            if child_type != "|":
                child_result = self._extract_type(child)
                # Flatten nested unions (Tree-sitter creates nested structures for multiple types)
                if child_result.get("type") == "union":
                    types.extend(child_result["types"])
                else:
                    types.append(child_result)

        return {"type": "union", "types": types}

    def extract_intersection_type(self, node) -> Dict[str, Any]:
        """
        Handle Type1 & Type2 & Type3.

        Args:
            node: AST node of type 'intersection_type'

        Returns:
            Dictionary: {"type": "intersection", "types": [...]}
        """
        types = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip the ampersand operator
            if child_type != "&":
                child_result = self._extract_type(child)
                # Flatten nested intersections (Tree-sitter creates nested structures for multiple types)
                if child_result.get("type") == "intersection":
                    types.extend(child_result["types"])
                else:
                    types.append(child_result)

        return {"type": "intersection", "types": types}

    def extract_tuple_type(self, node) -> Dict[str, Any]:
        """
        Handle [Type1, Type2, ...Type3].

        Supports:
        - Regular elements: Type
        - Optional elements: Type?
        - Rest elements: ...Type

        Args:
            node: AST node of type 'tuple_type'

        Returns:
            Dictionary: {"type": "tuple", "elements": [...]}
        """
        elements = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Skip brackets and commas
            if child_type in ["[", "]", ","]:
                continue

            # Handle rest element: ...Type
            elif child_type == "rest_type":
                rest_type = None
                for rest_child in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(rest_child) != "...":
                        rest_type = self._extract_type(rest_child)
                        break
                if rest_type:
                    elements.append({"kind": "rest", "type": rest_type})

            # Handle optional element: Type?
            elif child_type == "optional_type":
                optional_type = None
                for opt_child in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(opt_child) != "?":
                        optional_type = self._extract_type(opt_child)
                        break
                if optional_type:
                    elements.append({"kind": "optional", "type": optional_type})

            # Regular element
            else:
                elements.append({"kind": "required", "type": self._extract_type(child)})

        return {"type": "tuple", "elements": elements}

    def extract_mapped_type(self, node) -> Dict[str, Any]:
        """
        Handle { [K in keyof T]: T[K] }.

        Args:
            node: AST node of type 'mapped_type_clause'

        Returns:
            Dictionary: {
                "type": "mapped",
                "parameter": "K",
                "constraint": {...},
                "template": {...}
            }
        """
        parameter = None
        constraint = None
        template = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Type parameter: K
            if child_type in ["type_identifier", "identifier"]:
                if parameter is None:
                    parameter = self.analyzer.get_text(child)

            # Constraint: keyof T (after "in")
            # This is often an index_type_query or other type
            elif child_type in ["index_type_query", "type_identifier", "nested_type_identifier"]:
                if constraint is None:
                    constraint = self._extract_type(child)

            # Template: T[K] (the value type)
            elif child_type == "type_annotation":
                template = self.extract_type_annotation(child)

        return {
            "type": "mapped",
            "parameter": parameter,
            "constraint": constraint,
            "template": template
        }

    def extract_conditional_type(self, node) -> Dict[str, Any]:
        """
        Handle T extends U ? X : Y.

        Args:
            node: AST node of type 'conditional_type'

        Returns:
            Dictionary: {
                "type": "conditional",
                "check": {...},
                "extends": {...},
                "trueType": {...},
                "falseType": {...}
            }
        """
        check_type = None
        extends_type = None
        true_type = None
        false_type = None

        children = list(self.analyzer.get_node_children(node))

        # Parse: CheckType extends ExtendsType ? TrueType : FalseType
        # Children are typically: [check, 'extends', extends_type, '?', true_type, ':', false_type]
        i = 0
        while i < len(children):
            child = children[i]
            child_type = self.analyzer.get_node_type(child)

            if child_type == "extends":
                # Previous child was check type
                if i > 0 and check_type is None:
                    check_type = self._extract_type(children[i - 1])
                # Next child is extends type
                if i + 1 < len(children):
                    extends_type = self._extract_type(children[i + 1])
                    i += 1
            elif child_type == "?":
                # Next child is true type
                if i + 1 < len(children):
                    true_type = self._extract_type(children[i + 1])
                    i += 1
            elif child_type == ":":
                # Next child is false type
                if i + 1 < len(children):
                    false_type = self._extract_type(children[i + 1])
                    i += 1

            i += 1

        return {
            "type": "conditional",
            "check": check_type,
            "extends": extends_type,
            "trueType": true_type,
            "falseType": false_type
        }

    def extract_index_type_query(self, node) -> Dict[str, Any]:
        """
        Handle keyof T.

        Args:
            node: AST node of type 'index_type_query'

        Returns:
            Dictionary: {"type": "keyof", "target": {...}}
        """
        target = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip "keyof" keyword
            if child_type != "keyof":
                target = self._extract_type(child)
                break

        return {"type": "keyof", "target": target}

    def extract_lookup_type(self, node) -> Dict[str, Any]:
        """
        Handle T[K] or T['property'].

        Args:
            node: AST node of type 'lookup_type'

        Returns:
            Dictionary: {"type": "lookup", "object": {...}, "index": {...}}
        """
        object_type = None
        index_type = None

        children = list(self.analyzer.get_node_children(node))

        # Parse: Object[Index]
        # Children are typically: [object, '[', index, ']']
        for i, child in enumerate(children):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["[", "]"]:
                continue
            elif object_type is None:
                object_type = self._extract_type(child)
            elif index_type is None:
                index_type = self._extract_type(child)

        return {"type": "lookup", "object": object_type, "index": index_type}

    def extract_type_predicate(self, node) -> Dict[str, Any]:
        """
        Handle x is Type and asserts x is Type.

        Args:
            node: AST node of type 'type_predicate'

        Returns:
            Dictionary: {
                "type": "predicate",
                "parameter": "x",
                "asserts": True/False,
                "predicateType": {...}
            }
        """
        parameter = None
        asserts = False
        predicate_type = None

        children = list(self.analyzer.get_node_children(node))

        for i, child in enumerate(children):
            child_type = self.analyzer.get_node_type(child)

            if child_type == "asserts":
                asserts = True
            elif child_type in ["identifier", "this"]:
                parameter = self.analyzer.get_text(child)
            elif child_type == "is":
                # Next child is the type
                if i + 1 < len(children):
                    predicate_type = self._extract_type(children[i + 1])

        return {
            "type": "predicate",
            "parameter": parameter,
            "asserts": asserts,
            "predicateType": predicate_type
        }

    def _extract_generic_type(self, node) -> Dict[str, Any]:
        """
        Extract generic type: Array<T>, Promise<string>.

        Args:
            node: AST node of type 'generic_type'

        Returns:
            Dictionary: {"type": "generic", "name": "...", "typeArguments": [...]}
        """
        name = None
        type_arguments = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["type_identifier", "identifier", "nested_type_identifier"]:
                name = self.analyzer.get_text(child)
            elif child_type == "type_arguments":
                type_arguments = self._extract_type_arguments(child)

        return {"type": "generic", "name": name, "typeArguments": type_arguments}

    def _extract_type_arguments(self, node) -> List[Dict[str, Any]]:
        """
        Extract type arguments from type_arguments node.

        Args:
            node: AST node of type 'type_arguments'

        Returns:
            List of type AST dictionaries
        """
        type_args = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip angle brackets and commas
            if child_type not in ["<", ">", ","]:
                type_args.append(self._extract_type(child))

        return type_args

    def _extract_array_type(self, node) -> Dict[str, Any]:
        """
        Extract array type: Type[].

        Args:
            node: AST node of type 'array_type'

        Returns:
            Dictionary: {"type": "array", "elementType": {...}}
        """
        element_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip brackets
            if child_type not in ["[", "]"]:
                element_type = self._extract_type(child)
                break

        return {"type": "array", "elementType": element_type}

    def _extract_function_type(self, node) -> Dict[str, Any]:
        """
        Extract function type: (args) => ReturnType.

        Args:
            node: AST node of type 'function_type'

        Returns:
            Dictionary: {"type": "function", "parameters": [...], "returnType": {...}}
        """
        parameters = []
        return_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type == "formal_parameters":
                parameters = self._extract_function_parameters(child)
            elif child_type in ["type_annotation", "predefined_type", "type_identifier", "generic_type"]:
                # Return type (after =>)
                if return_type is None:
                    return_type = self._extract_type(child)

        return {"type": "function", "parameters": parameters, "returnType": return_type}

    def _extract_function_parameters(self, node) -> List[Dict[str, Any]]:
        """
        Extract function type parameters.

        Args:
            node: AST node of type 'formal_parameters'

        Returns:
            List of parameter dictionaries
        """
        params = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Skip punctuation
            if child_type in ["(", ")", ","]:
                continue

            # Required parameter
            elif child_type == "required_parameter":
                param = self._extract_parameter(child)
                if param:
                    params.append(param)

            # Optional parameter
            elif child_type == "optional_parameter":
                param = self._extract_parameter(child)
                if param:
                    param["optional"] = True
                    params.append(param)

            # Rest parameter
            elif child_type == "rest_pattern":
                param = self._extract_parameter(child)
                if param:
                    param["rest"] = True
                    params.append(param)

        return params

    def _extract_parameter(self, node) -> Optional[Dict[str, Any]]:
        """
        Extract a single function type parameter.

        Args:
            node: Parameter AST node

        Returns:
            Dictionary with name and type
        """
        param_name = None
        param_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["identifier", "pattern"]:
                param_name = self.analyzer.get_text(child)
            elif child_type == "type_annotation":
                param_type = self.extract_type_annotation(child)

        if param_name:
            return {"name": param_name, "type": param_type}

        return None

    def _extract_constructor_type(self, node) -> Dict[str, Any]:
        """
        Extract constructor type: new (args) => InstanceType.

        Args:
            node: AST node of type 'constructor_type'

        Returns:
            Dictionary: {"type": "constructor", "parameters": [...], "returnType": {...}}
        """
        parameters = []
        return_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type == "formal_parameters":
                parameters = self._extract_function_parameters(child)
            elif child_type != "new":
                # Return type
                if return_type is None:
                    return_type = self._extract_type(child)

        return {"type": "constructor", "parameters": parameters, "returnType": return_type}

    def _extract_readonly_type(self, node) -> Dict[str, Any]:
        """
        Extract readonly type: readonly Type.

        Args:
            node: AST node of type 'readonly_type'

        Returns:
            Dictionary: {"type": "readonly", "innerType": {...}}
        """
        inner_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip "readonly" keyword
            if child_type != "readonly":
                inner_type = self._extract_type(child)
                break

        return {"type": "readonly", "innerType": inner_type}

    def _extract_object_type(self, node) -> Dict[str, Any]:
        """
        Extract object type: { prop: Type; method(): ReturnType }.

        Args:
            node: AST node of type 'object_type'

        Returns:
            Dictionary: {"type": "object", "members": [...]}
        """
        members = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Skip braces and semicolons
            if child_type in ["{", "}", ";"]:
                continue

            # Property signature
            elif child_type == "property_signature":
                member = self._extract_property_signature(child)
                if member:
                    members.append(member)

            # Method signature
            elif child_type == "method_signature":
                member = self._extract_method_signature(child)
                if member:
                    members.append(member)

            # Index signature
            elif child_type == "index_signature":
                member = self._extract_index_signature(child)
                if member:
                    members.append(member)

        return {"type": "object", "members": members}

    def _extract_property_signature(self, node) -> Optional[Dict[str, Any]]:
        """Extract property signature from object type."""
        prop_name = None
        prop_type = None
        optional = False
        readonly = False

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type == "readonly":
                readonly = True
            elif child_type in ["property_identifier", "identifier"]:
                prop_name = self.analyzer.get_text(child)
            elif child_type == "?":
                optional = True
            elif child_type == "type_annotation":
                prop_type = self.extract_type_annotation(child)

        if prop_name:
            return {
                "kind": "property",
                "name": prop_name,
                "type": prop_type,
                "optional": optional,
                "readonly": readonly
            }

        return None

    def _extract_method_signature(self, node) -> Optional[Dict[str, Any]]:
        """Extract method signature from object type."""
        method_name = None
        parameters = []
        return_type = None
        optional = False

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["property_identifier", "identifier"]:
                method_name = self.analyzer.get_text(child)
            elif child_type == "?":
                optional = True
            elif child_type == "formal_parameters":
                parameters = self._extract_function_parameters(child)
            elif child_type == "type_annotation":
                return_type = self.extract_type_annotation(child)

        if method_name:
            return {
                "kind": "method",
                "name": method_name,
                "parameters": parameters,
                "returnType": return_type,
                "optional": optional
            }

        return None

    def _extract_index_signature(self, node) -> Optional[Dict[str, Any]]:
        """Extract index signature from object type."""
        key_name = None
        key_type = None
        value_type = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            if child_type in ["identifier"]:
                key_name = self.analyzer.get_text(child)
            elif child_type == "type_annotation":
                # Could be key type or value type
                if key_type is None:
                    key_type = self.extract_type_annotation(child)
                else:
                    value_type = self.extract_type_annotation(child)

        return {
            "kind": "index",
            "keyName": key_name,
            "keyType": key_type,
            "valueType": value_type
        }

    def _extract_parenthesized_type(self, node) -> Dict[str, Any]:
        """
        Extract parenthesized type: (Type).

        Args:
            node: AST node of type 'parenthesized_type'

        Returns:
            The inner type (unwraps parentheses)
        """
        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip parentheses
            if child_type not in ["(", ")"]:
                return self._extract_type(child)

        return {"type": "unknown", "name": "()"}

    def _extract_type_query(self, node) -> Dict[str, Any]:
        """
        Extract type query: typeof value.

        Args:
            node: AST node of type 'type_query'

        Returns:
            Dictionary: {"type": "typeof", "value": "..."}
        """
        value = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip "typeof" keyword
            if child_type != "typeof":
                value = self.analyzer.get_text(child)
                break

        return {"type": "typeof", "value": value}

    def _extract_infer_type(self, node) -> Dict[str, Any]:
        """
        Extract infer type: infer R.

        Args:
            node: AST node of type 'infer_type'

        Returns:
            Dictionary: {"type": "infer", "name": "R"}
        """
        name = None

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)
            # Skip "infer" keyword
            if child_type in ["type_identifier", "identifier"]:
                name = self.analyzer.get_text(child)
                break

        return {"type": "infer", "name": name}
