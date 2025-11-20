"""
Documentation parsers for various language documentation formats.

This package provides parsers for different documentation comment formats:
- XMLDocParser: C# XML documentation comments (///)
- JSDocParser: JavaScript/TypeScript JSDoc comments (/** */)
- YARDDocParser: Ruby YARD documentation comments (#)
- PythonDocstringParser: Python docstrings (""" """)
"""

from typing import Dict

from code_analysis.analyzers.doc_parsers.base import DocParser
from code_analysis.analyzers.doc_parsers.jsdoc_parser import JSDocParser
from code_analysis.analyzers.doc_parsers.xml_parser import XMLDocParser
from code_analysis.analyzers.doc_parsers.yard_parser import YARDDocParser
from code_analysis.analyzers.doc_parsers.python_docstring_parser import PythonDocstringParser

__all__ = [
    "DocParser",
    "XMLDocParser",
    "JSDocParser",
    "YARDDocParser",
    "PythonDocstringParser",
    "DocParserFactory",
]


class DocParserFactory:
    """
    Factory for creating language-specific documentation parsers.

    Provides a centralized way to instantiate the appropriate DocParser
    subclass based on the documentation format.
    """

    _parsers: Dict[str, type] = {
        "xml": XMLDocParser,
        "csharp": XMLDocParser,
        "c_sharp": XMLDocParser,
        "jsdoc": JSDocParser,
        "javascript": JSDocParser,
        "typescript": JSDocParser,
        "tsdoc": JSDocParser,
        "yard": YARDDocParser,
        "ruby": YARDDocParser,
    }

    @classmethod
    def create(cls, format_name: str) -> DocParser:
        """
        Create appropriate documentation parser for the given format.

        Args:
            format_name: Documentation format identifier (lowercase)

        Returns:
            DocParser instance for the format

        Raises:
            ValueError: If format is not supported
        """
        format_name = format_name.lower()

        parser_class = cls._parsers.get(format_name)
        if not parser_class:
            raise ValueError(f"No documentation parser available for format: {format_name}")

        return parser_class()

    @classmethod
    def register(cls, format_name: str, parser_class: type):
        """
        Register a custom documentation parser for a format.

        Args:
            format_name: Format identifier (lowercase)
            parser_class: DocParser subclass
        """
        cls._parsers[format_name] = parser_class
