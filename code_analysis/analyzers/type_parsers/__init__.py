"""
Type parsers for various language type annotation formats.

This package provides parsers for extracting and normalizing type information:
- PythonTypeParser: Python type annotations
- CSharpTypeParser: C# type annotations
- JavaScriptTypeParser: JSDoc type annotations
- TypeScriptTypeParser: TypeScript type annotations
- RubyTypeParser: YARD type annotations
- TypeScriptTypeExtractor: Advanced TypeScript type extraction
"""

from typing import Any, Dict

from code_analysis.analyzers.type_parsers.base import TypeParser
from code_analysis.analyzers.type_parsers.python_type_parser import PythonTypeParser
from code_analysis.analyzers.type_parsers.csharp_type_parser import CSharpTypeParser
from code_analysis.analyzers.type_parsers.javascript_type_parser import JavaScriptTypeParser
from code_analysis.analyzers.type_parsers.typescript_type_parser import TypeScriptTypeParser
from code_analysis.analyzers.type_parsers.ruby_type_parser import RubyTypeParser
from code_analysis.analyzers.type_parsers.typescript_types import TypeScriptTypeExtractor

__all__ = [
    "TypeParser",
    "PythonTypeParser",
    "CSharpTypeParser",
    "JavaScriptTypeParser",
    "TypeScriptTypeParser",
    "RubyTypeParser",
    "TypeScriptTypeExtractor",
    "TypeParserFactory",
]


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
