"""
Base type parser abstract class.

This module provides the abstract base class for language-specific type parsers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional


class TypeParser(ABC):
    """
    Abstract base class for language-specific type parsers.

    Subclasses implement type extraction logic for specific languages,
    converting AST nodes to normalized type strings.
    """

    def __init__(self, analyzer: Any) -> None:
        """
        Initialize type parser with reference to analyzer.

        Args:
            analyzer: The language analyzer instance (provides AST utilities)
        """
        self.analyzer = analyzer

    @abstractmethod
    def parse_type(self, node: Any) -> Optional[str]:
        """
        Parse type annotation from an AST node.

        Args:
            node: AST node containing type information

        Returns:
            Type string or None if no type found
        """
        pass

    @abstractmethod
    def normalize_type(self, type_str: str) -> str:
        """
        Normalize type string to canonical form.

        Handles language-specific type syntax variations and
        converts to a consistent representation.

        Args:
            type_str: Raw type string

        Returns:
            Normalized type string
        """
        pass

    def parse_generic_type(self, node: Any) -> Optional[str]:
        """
        Parse generic/parameterized type (e.g., List[T], Array<T>).

        Default implementation delegates to parse_type. Override for
        language-specific generic type handling.

        Args:
            node: AST node containing generic type information

        Returns:
            Generic type string or None
        """
        return self.parse_type(node)

    def parse_union_type(self, node: Any) -> Optional[str]:
        """
        Parse union type (e.g., Union[A, B], A | B).

        Default implementation delegates to parse_type. Override for
        language-specific union type handling.

        Args:
            node: AST node containing union type information

        Returns:
            Union type string or None
        """
        return self.parse_type(node)
