"""
Unified type parsing framework for extracting and normalizing type annotations across languages.

This module provides abstract base classes and language-specific implementations for parsing
type information from AST nodes. It standardizes type extraction across Python, C#, JavaScript,
TypeScript, and Ruby analyzers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional, List, Dict
from code_analysis.analyzers.utils import TreeWalker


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


class TypeParserFactory:
    """
    Factory for creating language-specific type parsers.

    Provides a centralized way to instantiate the appropriate TypeParser
    subclass based on the analyzer's language.
    """

    _parsers: Dict[str, type] = {
        "python": PythonTypeParser,
        "csharp": CSharpTypeParser,
        "c_sharp": CSharpTypeParser,
        "javascript": JavaScriptTypeParser,
        "typescript": TypeScriptTypeParser,
        "ruby": RubyTypeParser,
    }

    @classmethod
    def create(cls, analyzer: Any) -> TypeParser:
        """
        Create appropriate type parser for the given analyzer.

        Args:
            analyzer: Language analyzer instance

        Returns:
            TypeParser instance for the analyzer's language

        Raises:
            ValueError: If language is not supported
        """
        language = analyzer.get_language().lower()

        parser_class = cls._parsers.get(language)
        if not parser_class:
            raise ValueError(f"No type parser available for language: {language}")

        return parser_class(analyzer)

    @classmethod
    def register(cls, language: str, parser_class: type) -> None:
        """
        Register a custom type parser for a language.

        Args:
            language: Language identifier (lowercase)
            parser_class: TypeParser subclass
        """
        cls._parsers[language] = parser_class
