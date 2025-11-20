"""
Python type parser.

This module provides the PythonTypeParser for parsing Python type annotations.
"""

from typing import Any, Optional

from code_analysis.analyzers.type_parsers.base import TypeParser


class PythonTypeParser(TypeParser):
    """Type parser for Python type annotations."""

    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse Python type annotation from AST node.

        Handles:
        - Simple types: int, str, bool
        - Generic types: List[T], Dict[K, V]
        - Union types: Union[A, B], A | B (3.10+)
        - Optional types: Optional[T]

        Args:
            node: Type AST node (type annotation)

        Returns:
            Type string or None
        """
        if not node:
            return None

        node_type = self.analyzer.get_node_type(node)

        # For type annotation nodes, get the actual type child
        if node_type == "type":
            return self.analyzer.get_text(node)

        # Handle subscript (generic types like List[int])
        if node_type == "subscript":
            return self.analyzer.get_text(node)

        # Handle union types (PEP 604 syntax: int | str)
        if node_type == "binary_operator":
            left = right = None
            for child in self.analyzer.get_node_children(node):
                child_type = self.analyzer.get_node_type(child)
                if child_type == "|":
                    continue
                if not left:
                    left = self.parse_type(child)
                else:
                    right = self.parse_type(child)
            if left and right:
                return f"{left} | {right}"

        # Fallback: get text representation
        return self.analyzer.get_text(node)

    def normalize_type(self, type_str: str) -> str:
        """
        Normalize Python type string.

        Converts:
        - Optional[T] → T | None
        - typing.List[T] → list[T]
        - typing.Dict[K,V] → dict[K,V]

        Args:
            type_str: Raw Python type string

        Returns:
            Normalized type string
        """
        if not type_str:
            return "Any"

        # Remove typing module prefix
        type_str = type_str.replace("typing.", "")

        # Convert Optional[T] to T | None
        if type_str.startswith("Optional[") and type_str.endswith("]"):
            inner = type_str[9:-1]
            return f"{inner} | None"

        # Lowercase built-in generics (list, dict, set, tuple)
        for old, new in [("List[", "list["), ("Dict[", "dict["),
                         ("Set[", "set["), ("Tuple[", "tuple[")]:
            type_str = type_str.replace(old, new)

        return type_str
