"""
C# type parser.

This module provides the CSharpTypeParser for parsing C# type annotations.
"""

from typing import Any, Optional

from code_analysis.analyzers.type_parsers.base import TypeParser


class CSharpTypeParser(TypeParser):
    """Type parser for C# type annotations."""

    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse C# type annotation from AST node.

        Handles:
        - Simple types: int, string, bool
        - Generic types: List<T>, Dictionary<K,V>
        - Nullable types: int?, string?
        - Array types: int[], string[]

        Args:
            node: Type AST node

        Returns:
            Type string or None
        """
        if not node:
            return None

        node_type = self.analyzer.get_node_type(node)

        # For type nodes, just get the text
        if node_type == "type":
            return self.analyzer.get_text(node)

        # For predefined types (int, string, etc.)
        if node_type == "predefined_type":
            return self.analyzer.get_text(node)

        # For generic names (List<T>)
        if node_type == "generic_name":
            return self.analyzer.get_text(node)

        # For nullable types (int?)
        if node_type == "nullable_type":
            return self.analyzer.get_text(node)

        # For array types (int[])
        if node_type == "array_type":
            return self.analyzer.get_text(node)

        # Fallback
        return self.analyzer.get_text(node)

    def normalize_type(self, type_str: str) -> str:
        """
        Normalize C# type string.

        Converts:
        - System.Int32 → int
        - System.String → string

        Args:
            type_str: Raw C# type string

        Returns:
            Normalized type string
        """
        if not type_str:
            return "object"

        # Map .NET types to C# keywords
        type_map = {
            "System.Int32": "int",
            "System.Int64": "long",
            "System.String": "string",
            "System.Boolean": "bool",
            "System.Double": "double",
            "System.Decimal": "decimal",
            "System.Object": "object",
        }

        return type_map.get(type_str, type_str)
