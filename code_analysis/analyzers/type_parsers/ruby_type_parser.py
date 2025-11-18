"""
Ruby type parser.

This module provides the RubyTypeParser for parsing YARD type annotations.
"""

from typing import Any, Optional

from code_analysis.analyzers.type_parsers.base import TypeParser


class RubyTypeParser(TypeParser):
    """Type parser for Ruby (YARD) type annotations."""

    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse Ruby type from AST node.

        Ruby doesn't have native type annotations, but YARD comments
        provide type information. This parser handles YARD type syntax.

        Args:
            node: Type annotation node (Ruby 3+ RBS types)

        Returns:
            Type string or None
        """
        if not node:
            return None

        # Ruby doesn't have type annotations in AST (pre-RBS),
        # types come from YARD comments parsed separately
        return None

    def parse_yard_type(self, type_str: str) -> str:
        """
        Parse type from YARD comment tag.

        Handles YARD type syntax:
        - [String] → String
        - [Array<String>] → Array<String>
        - [String, Integer, nil] → String | Integer | nil
        - [#read, #write] → Readable & Writable (duck typing)

        Args:
            type_str: Type string from YARD tag (may include brackets)

        Returns:
            Parsed type string
        """
        if not type_str:
            return "Object"

        # Remove square brackets if present: [Type] → Type
        type_str = type_str.strip()
        if type_str.startswith("[") and type_str.endswith("]"):
            type_str = type_str[1:-1].strip()

        # Convert comma-separated types to union: String, Integer → String | Integer
        if ", " in type_str and not "<" in type_str:
            types = [t.strip() for t in type_str.split(",")]
            return " | ".join(types)

        return type_str

    def normalize_type(self, type_str: str) -> str:
        """
        Normalize Ruby type string.

        Converts YARD types to consistent format:
        - TrueClass, FalseClass → Boolean
        - NilClass → nil

        Args:
            type_str: Raw Ruby type string

        Returns:
            Normalized type string
        """
        if not type_str:
            return "Object"

        # Map Ruby class names to common types
        type_map = {
            "TrueClass": "Boolean",
            "FalseClass": "Boolean",
            "NilClass": "nil",
            "Fixnum": "Integer",
            "Bignum": "Integer",
        }

        # Replace each occurrence
        for old, new in type_map.items():
            type_str = type_str.replace(old, new)

        return type_str
