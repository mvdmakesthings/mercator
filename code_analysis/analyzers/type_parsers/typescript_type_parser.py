"""
TypeScript type parser.

This module provides the TypeScriptTypeParser for parsing TypeScript type annotations.
"""

from typing import Any, Optional

from code_analysis.analyzers.type_parsers.javascript_type_parser import JavaScriptTypeParser


class TypeScriptTypeParser(JavaScriptTypeParser):
    """Type parser for TypeScript type annotations."""

    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse TypeScript type annotation from AST node.

        Handles:
        - Simple types: string, number, boolean
        - Generic types: Array<T>, Map<K,V>
        - Union types: A | B
        - Intersection types: A & B
        - Tuple types: [string, number]
        - Function types: (x: string) => number

        Args:
            node: Type AST node

        Returns:
            Type string or None
        """
        if not node:
            return None

        node_type = self.analyzer.get_node_type(node)

        # For type_annotation nodes, get the actual type child
        if node_type == "type_annotation":
            children = self.analyzer.get_node_children(node)
            # Skip the colon (:), get the actual type
            if children and len(children) > 1:
                return self.parse_type(children[1])

        # For most type nodes, the text representation is accurate
        if node_type in {"predefined_type", "type_identifier", "generic_type",
                         "union_type", "intersection_type", "tuple_type",
                         "function_type", "array_type"}:
            return self.analyzer.get_text(node)

        # Fallback
        return self.analyzer.get_text(node)

    def normalize_type(self, type_str: str) -> str:
        """
        Normalize TypeScript type string.

        Ensures consistent spacing and formatting:
        - string|number → string | number
        - string&number → string & number

        Args:
            type_str: Raw TypeScript type string

        Returns:
            Normalized type string
        """
        if not type_str:
            return "any"

        # Add spaces around union and intersection operators
        type_str = type_str.replace("|", " | ").replace("&", " & ")

        # Remove extra spaces
        while "  " in type_str:
            type_str = type_str.replace("  ", " ")

        return type_str.strip()
