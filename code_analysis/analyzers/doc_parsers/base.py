"""
Base documentation parser abstract class.

This module provides the abstract base class for language-specific documentation parsers.
"""

import logging
import re
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger(__name__)

from code_analysis.models import AnyDocumentation


class DocParser(ABC):
    """
    Abstract base class for language-specific documentation parsers.

    Provides a unified interface for parsing different documentation formats
    (JSDoc, YARD, XML comments, Python docstrings) into a common StructuredDocumentation
    model. Each concrete parser handles language-specific syntax while returning
    consistent output.

    Subclasses must implement:
        - parse(): Main parsing method that extracts structured documentation
        - Optional: Override _clean_text() for format-specific text normalization

    Supported formats (via subclasses):
        - JSDoc (JavaScript/TypeScript): /** @param {Type} name Description */
        - XML (C#): /// <param name="foo">Description</param>
        - YARD (Ruby): # @param [Type] name Description
        - Docstrings (Python): Via separate PythonDocstringParser

    The base class provides common utilities like _clean_text() for normalizing
    whitespace and line endings across all parsers.

    Example:
        >>> parser = JSDocParser()
        >>> doc = parser.parse("/** @param {string} name User name */")
        >>> print(doc.parameters['name'].description)
        'User name'

    Note:
        This is an ABC (Abstract Base Class) and cannot be instantiated directly.
        Use DocParserFactory.create() to get the appropriate parser for a format,
        or instantiate concrete subclasses (JSDocParser, XMLDocParser, YARDDocParser).
    """

    @abstractmethod
    def parse(self, doc_text: str) -> Optional[AnyDocumentation]:
        """
        Parse documentation text into structured format.

        Takes raw documentation text (comment block with markers) and extracts all
        structured information including parameters, return values, exceptions,
        examples, and metadata. This is the main entry point for all parsers.

        Implementations should:
        1. Remove comment markers (///, /**, #, etc.)
        2. Split into summary/details and tags sections
        3. Extract and parse tags (@param, @returns, <param>, etc.)
        4. Return StructuredDocumentation if tags found, Documentation if plain text

        Args:
            doc_text: Raw documentation comment text, including comment markers
                (///, /**, #, etc.). Markers are stripped during parsing. May include
                multiple lines and embedded formatting.

        Returns:
            StructuredDocumentation if structured tags/elements found (parameters,
            returns, exceptions, etc.), Documentation for simple text-only comments,
            or None if no documentation present or parsing fails.

        Raises:
            NotImplementedError: If called on abstract base class directly.

        Example:
            >>> # JSDoc example
            >>> parser = JSDocParser()
            >>> doc = parser.parse('''
            ... /**
            ...  * Adds two numbers.
            ...  * @param {number} a First number
            ...  * @param {number} b Second number
            ...  * @returns {number} Sum of a and b
            ...  */
            ... ''')
            >>> isinstance(doc, StructuredDocumentation)
            True
            >>> doc.summary
            'Adds two numbers.'
            >>> len(doc.parameters)
            2

        Note:
            Parsers are lenient with malformed documentation. If structured parsing
            fails, they fall back to simple Documentation objects or return None
            rather than raising exceptions, ensuring analysis continues.
        """
        pass

    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize documentation text.

        Removes extra whitespace, normalizes line endings, and trims.

        Args:
            text: Raw text to clean

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Strip leading/trailing whitespace
        text = text.strip()

        # Collapse multiple spaces
        text = re.sub(r" +", " ", text)

        return text
