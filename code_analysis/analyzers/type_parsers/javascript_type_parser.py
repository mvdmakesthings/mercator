"""
JavaScript type parser.

This module provides the JavaScriptTypeParser for parsing JSDoc type annotations.
"""

from typing import Any, Optional

from code_analysis.analyzers.type_parsers.base import TypeParser


class JavaScriptTypeParser(TypeParser):
    """Type parser for JavaScript (JSDoc) type annotations."""

    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse JavaScript type from AST node.

        JavaScript doesn't have native type annotations, but JSDoc comments
        provide type information. This parser extracts types from JSDoc tags.

        Args:
            node: Type annotation node (rare in plain JS)

        Returns:
            Type string or None
        """
        if not node:
            return None

        # JavaScript doesn't have type annotations in AST,
        # types come from JSDoc comments parsed separately
        return None

    def parse_jsdoc_type(self, type_str: str) -> str:
        """
        Parse type from JSDoc comment tag.

        Handles JSDoc type syntax:
        - {string} → string
        - {Array<string>} → Array<string>
        - {string|number} → string | number

        Args:
            type_str: Type string from JSDoc tag (may include braces)

        Returns:
            Parsed type string
        """
        if not type_str:
            return "any"

        # Remove curly braces if present: {Type} → Type
        type_str = type_str.strip()
        if type_str.startswith("{") and type_str.endswith("}"):
            type_str = type_str[1:-1].strip()

        return type_str

    def normalize_type(self, type_str: str) -> str:
        """
        Normalize JavaScript type string.

        Converts JSDoc types to consistent format:
        - Array<T> preferred over T[]
        - string|number → string | number (add spaces)

        Args:
            type_str: Raw JavaScript type string

        Returns:
            Normalized type string
        """
        if not type_str:
            return "any"

        # Add spaces around union operator
        type_str = type_str.replace("|", " | ")

        # Remove extra spaces
        while "  " in type_str:
            type_str = type_str.replace("  ", " ")

        return type_str.strip()
