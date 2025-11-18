"""
Unified documentation parsing framework for extracting structured docs across languages.

This module provides abstract base classes and language-specific implementations for parsing
documentation comments from various formats (XML, JSDoc, YARD, Python docstrings) into a
standardized StructuredDocumentation model.
"""

import logging
import re
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from xml.etree.ElementTree import ParseError

logger = logging.getLogger(__name__)

from code_analysis.models import (
    AnyDocumentation,
    Documentation,
    ExceptionDoc,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)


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


class XMLDocParser(DocParser):
    """
    Parser for C# XML documentation comments.

    Parses XML-structured comments starting with /// and extracts:
    - <summary>: Short description
    - <remarks>: Detailed description
    - <param name="x">: Parameter documentation
    - <returns>: Return value documentation
    - <exception cref="Type">: Exception documentation
    - <example>: Code examples
    - <seealso cref="..."/>: Related references
    - <typeparam name="T">: Generic type parameter documentation
    """

    def parse(self, doc_text: str) -> Optional[AnyDocumentation]:
        """
        Parse C# XML documentation comment.

        Args:
            doc_text: Raw comment text with /// prefixes

        Returns:
            StructuredDocumentation if XML tags found, Documentation for
            simple text, or None if parsing fails
        """
        if not doc_text:
            return None

        try:
            # Remove /// prefixes and clean up
            lines = []
            for line in doc_text.split("\n"):
                line = line.strip()
                if line.startswith("///"):
                    line = line[3:].strip()
                lines.append(line)

            xml_content = "\n".join(lines)

            # Wrap in root element for parsing
            wrapped_xml = f"<doc>{xml_content}</doc>"

            try:
                root = ET.fromstring(wrapped_xml)
            except ParseError:
                # If XML parsing fails, treat as simple documentation
                text = re.sub(r"<[^>]+>", "", xml_content).strip()
                if text:
                    return Documentation(summary=text)
                return None

            # Extract structured documentation components
            summary = self._extract_element_text(root, "summary")
            details = self._extract_element_text(root, "remarks")
            parameters = self._extract_parameters(root)
            returns = self._extract_returns(root)
            exceptions = self._extract_exceptions(root)
            examples = self._extract_examples(root)
            see_also = self._extract_see_also(root)
            notes = self._extract_typeparam_notes(root)

            # Return structured doc if we have structured content
            if parameters or returns or exceptions or examples or see_also or notes:
                return StructuredDocumentation(
                    summary=summary or "",
                    details=details,
                    parameters=parameters,
                    returns=returns,
                    exceptions=exceptions,
                    examples=examples,
                    see_also=see_also,
                    notes=notes
                )
            # Otherwise return simple doc
            elif summary:
                return Documentation(summary=summary, details=details)

            return None

        except (ParseError, ValueError, TypeError, AttributeError) as e:
            # Specific exceptions from XML parsing and documentation extraction:
            # - ParseError: XML syntax errors in documentation comments
            # - ValueError: Invalid XML structure or empty elements
            # - TypeError: Type mismatches in element processing
            # - AttributeError: Missing attributes on XML elements
            # Graceful degradation: return None rather than failing analysis
            logger.debug(f"Failed to parse XML documentation: {e}")
            return None

    def _extract_element_text(self, root: ET.Element, tag: str) -> Optional[str]:
        """Extract text from a specific XML tag."""
        element = root.find(tag)
        if element is not None:
            return self._extract_xml_text(element)
        return None

    def _extract_xml_text(self, element: ET.Element) -> str:
        """
        Extract text content from XML element, including nested elements.

        Handles both direct text and text within nested tags like <para>,
        <c>, <code>, etc.

        Args:
            element: XML element to extract text from

        Returns:
            Cleaned text content with normalized whitespace
        """
        text_parts = []

        # Get text directly in this element
        if element.text:
            text_parts.append(element.text.strip())

        # Get text from child elements
        for child in element:
            child_text = self._extract_xml_text(child)
            if child_text:
                text_parts.append(child_text)
            if child.tail:
                text_parts.append(child.tail.strip())

        # Join and clean up whitespace
        full_text = " ".join(text_parts)
        full_text = re.sub(r"\s+", " ", full_text).strip()

        return full_text

    def _extract_parameters(self, root: ET.Element) -> Dict[str, ParameterDoc]:
        """Extract <param> tags."""
        parameters: Dict[str, ParameterDoc] = {}

        for param_elem in root.findall("param"):
            param_name = param_elem.get("name")
            if param_name:
                param_desc = self._extract_xml_text(param_elem)
                parameters[param_name] = ParameterDoc(
                    name=param_name,
                    description=param_desc
                )

        return parameters

    def _extract_returns(self, root: ET.Element) -> Optional[ReturnDoc]:
        """Extract <returns> tag."""
        returns_elem = root.find("returns")
        if returns_elem is not None:
            return_desc = self._extract_xml_text(returns_elem)
            return ReturnDoc(description=return_desc)
        return None

    def _extract_exceptions(self, root: ET.Element) -> List[ExceptionDoc]:
        """Extract <exception> tags."""
        exceptions = []

        for exception_elem in root.findall("exception"):
            exception_type = exception_elem.get("cref", "Exception")
            exception_desc = self._extract_xml_text(exception_elem)
            exceptions.append(ExceptionDoc(
                type=exception_type,
                description=exception_desc
            ))

        return exceptions

    def _extract_examples(self, root: ET.Element) -> List[str]:
        """Extract <example> tags."""
        examples = []

        for example_elem in root.findall("example"):
            example_text = self._extract_xml_text(example_elem)
            examples.append(example_text)

        return examples

    def _extract_see_also(self, root: ET.Element) -> List[str]:
        """Extract <seealso> tags."""
        see_also = []

        for seealso_elem in root.findall("seealso"):
            cref = seealso_elem.get("cref")
            if cref:
                see_also.append(cref)

        return see_also

    def _extract_typeparam_notes(self, root: ET.Element) -> Optional[str]:
        """Extract <typeparam> tags as notes."""
        typeparam_notes = []

        for typeparam_elem in root.findall("typeparam"):
            param_name = typeparam_elem.get("name")
            param_desc = self._extract_xml_text(typeparam_elem)
            if param_name and param_desc:
                typeparam_notes.append(f"Type parameter {param_name}: {param_desc}")

        return "\n".join(typeparam_notes) if typeparam_notes else None


class JSDocParser(DocParser):
    """
    Parser for JavaScript/TypeScript JSDoc comments.

    Parses JSDoc/TSDoc-structured comments and extracts:
    - Description (summary and details)
    - @param {type} name - description
    - @returns {type} description
    - @throws {ErrorType} description
    - @deprecated message
    - @example code
    - @see reference
    """

    def parse(self, doc_text: str) -> Optional[AnyDocumentation]:
        """
        Parse JSDoc/TSDoc comment.

        Args:
            doc_text: Raw JSDoc comment text

        Returns:
            StructuredDocumentation if tags are found, Documentation for simple
            comments, or None if no documentation
        """
        if not doc_text:
            return None

        # Remove comment markers (/** */ and *)
        cleaned_lines = self._clean_jsdoc_comment(doc_text)
        full_text = '\n'.join(cleaned_lines).strip()

        if not full_text:
            return None

        # Find the first @ tag to split summary from tags
        tag_match = re.search(r'^@', full_text, re.MULTILINE)

        if not tag_match:
            # No tags found, return simple Documentation
            paragraphs = full_text.split('\n\n', 1)
            summary = paragraphs[0].strip()
            details = paragraphs[1].strip() if len(paragraphs) > 1 else None
            return Documentation(
                summary=summary or "No description",
                details=details
            )

        # Split into summary/details and tags sections
        summary_section = full_text[:tag_match.start()].strip()
        tags_section = full_text[tag_match.start():].strip()

        # Parse summary and details
        if summary_section:
            paragraphs = summary_section.split('\n\n', 1)
            summary = paragraphs[0].strip()
            details = paragraphs[1].strip() if len(paragraphs) > 1 else None
        else:
            summary = ""
            details = None

        # Parse tags
        parameters, returns, exceptions, examples, see_also, deprecated = self._parse_jsdoc_tags(tags_section)

        # Return StructuredDocumentation if we have structured content
        if parameters or returns or exceptions or examples or see_also or deprecated:
            return StructuredDocumentation(
                summary=summary or "No description",
                details=details,
                parameters=parameters,
                returns=returns,
                exceptions=exceptions,
                examples=examples,
                see_also=see_also,
                deprecated=deprecated
            )

        # Otherwise return simple Documentation
        return Documentation(
            summary=summary or "No description",
            details=details
        )

    def _clean_jsdoc_comment(self, doc_text: str) -> List[str]:
        """
        Remove JSDoc comment markers from text.

        Strips /** */ delimiters and leading * from each line to extract clean
        documentation text. This normalization is required before parsing tags
        and descriptions.

        Processing steps:
        1. Split into lines
        2. Skip opening /** and closing */ lines
        3. Remove leading * and whitespace from each content line
        4. Preserve line structure for paragraph detection

        Args:
            doc_text: Raw JSDoc comment including /** */ markers and * prefixes.
                Example:
                /**
                 * Description here
                 * @param foo
                 */

        Returns:
            List of cleaned lines without markers. Empty lines preserved.
            Example result: ['Description here', '@param foo']

        Example:
            >>> parser = JSDocParser()
            >>> raw = "/**\n * Hello world\n * @param name\n */"
            >>> lines = parser._clean_jsdoc_comment(raw)
            >>> lines
            ['Hello world', '@param name']

        Note:
            Preserves empty lines to detect paragraph breaks in descriptions.
            Does not collapse whitespace - that's handled later in _clean_text().
        """
        lines = doc_text.split('\n')
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            # Skip opening/closing comment markers
            if line.startswith('/**') or line.startswith('*/'):
                continue
            # Remove leading * from each line
            if line.startswith('*'):
                line = line[1:].strip()
            cleaned_lines.append(line)

        return cleaned_lines

    def _parse_jsdoc_tags(self, tags_section: str):
        """
        Parse JSDoc tags section and extract structured information.

        Processes the tags section of a JSDoc comment (everything after the first @tag)
        and extracts parameters, return values, exceptions, examples, and other metadata.
        Uses regex to split on @ tags and routes each tag to specialized parsers.

        Supported tags:
        - @param/@parameter/@arg: Parameter documentation
        - @returns/@return: Return value documentation
        - @throws/@throw/@exception: Exception documentation
        - @deprecated: Deprecation notice
        - @example: Code examples
        - @see/@seealso: Related references

        Args:
            tags_section: String containing only the tags portion of JSDoc comment
                (after first @ symbol). Example: "@param {string} name ...\n@returns ..."

        Returns:
            Tuple of (parameters, returns, exceptions, examples, see_also, deprecated):
            - parameters: Dict[str, ParameterDoc] mapping param names to docs
            - returns: ReturnDoc | None for @returns tag
            - exceptions: List[ExceptionDoc] for @throws tags
            - examples: List[str] for @example tags
            - see_also: List[str] for @see tags
            - deprecated: str | None for @deprecated tag

        Example:
            >>> tags = '''
            ... @param {string} name User name
            ... @param {number} age User age
            ... @returns {User} Created user object
            ... @throws {ValueError} If age is negative
            ... '''
            >>> parser = JSDocParser()
            >>> params, ret, exc, ex, see, dep = parser._parse_jsdoc_tags(tags)
            >>> len(params)
            2
            >>> ret.type
            'User'

        Note:
            Tag parsing is lenient - malformed tags are skipped rather than causing errors.
            Tags are identified by @ at line start. Multi-line tag content is captured
            up to the next @ tag or end of section.
        """
        parameters: Dict[str, ParameterDoc] = {}
        returns = None
        exceptions = []
        examples = []
        see_also = []
        deprecated = None

        # Split tags section into individual tags
        tag_pattern = re.compile(r'^@(\w+)', re.MULTILINE)
        tag_positions = [(m.start(), m.group(1)) for m in tag_pattern.finditer(tags_section)]

        for i, (start_pos, tag_name) in enumerate(tag_positions):
            # Get the end position (start of next tag or end of string)
            end_pos = tag_positions[i + 1][0] if i + 1 < len(tag_positions) else len(tags_section)
            tag_content = tags_section[start_pos:end_pos].strip()

            # Remove the @tagname from the beginning
            tag_content = tag_content[len(tag_name) + 1:].strip()

            # Parse different tag types
            if tag_name in ('param', 'parameter', 'arg'):
                param_doc = self._parse_param_tag(tag_content)
                if param_doc:
                    parameters[param_doc.name] = param_doc
            elif tag_name in ('returns', 'return'):
                returns = self._parse_return_tag(tag_content)
            elif tag_name in ('throws', 'throw', 'exception'):
                exception_doc = self._parse_exception_tag(tag_content)
                if exception_doc:
                    exceptions.append(exception_doc)
            elif tag_name == 'deprecated':
                deprecated = tag_content if tag_content else "This element is deprecated"
            elif tag_name == 'example':
                if tag_content:
                    examples.append(tag_content)
            elif tag_name in ('see', 'seealso'):
                if tag_content:
                    see_also.append(tag_content)

        return parameters, returns, exceptions, examples, see_also, deprecated

    def _parse_param_tag(self, content: str) -> Optional[ParameterDoc]:
        """
        Parse @param tag.

        Formats:
        - {Type} name - description
        - {Type} [name] - description (optional)
        - name - description (no type)
        """
        if not content:
            return None

        param_type = None
        param_name = None
        description = ""
        optional = False

        # Try to extract type: {Type}
        type_match = re.match(r'^\{([^}]+)\}\s*', content)
        if type_match:
            param_type = type_match.group(1).strip()
            # Check if type indicates optional (ends with =)
            if param_type.endswith('='):
                optional = True
                param_type = param_type[:-1].strip()
            content = content[type_match.end():].strip()

        # Try to extract name (could be in brackets for optional): [name] or name
        optional_match = re.match(r'\[([^\]]+)\]', content)
        if optional_match:
            param_name = optional_match.group(1).strip()
            optional = True
            content = content[optional_match.end():].strip()
        else:
            name_match = re.match(r'(\w+)', content)
            if name_match:
                param_name = name_match.group(1).strip()
                content = content[name_match.end():].strip()

        # Extract description (after optional - separator)
        if content.startswith('-'):
            description = content[1:].strip()
        else:
            description = content.strip()

        if not param_name:
            return None

        return ParameterDoc(
            name=param_name,
            type=param_type,
            description=description or "No description",
            optional=optional
        )

    def _parse_return_tag(self, content: str) -> Optional[ReturnDoc]:
        """Parse @returns tag."""
        if not content:
            return None

        return_type = None
        description = content

        # Try to extract type: {Type}
        type_match = re.match(r'^\{([^}]+)\}\s*', content)
        if type_match:
            return_type = type_match.group(1).strip()
            description = content[type_match.end():].strip()

        # Remove leading dash if present
        if description.startswith('-'):
            description = description[1:].strip()

        return ReturnDoc(
            type=return_type,
            description=description or "No description"
        )

    def _parse_exception_tag(self, content: str) -> Optional[ExceptionDoc]:
        """Parse @throws tag."""
        if not content:
            return None

        exception_type = "Error"
        description = content

        # Try to extract type in braces: {ErrorType}
        type_match = re.match(r'^\{([^}]+)\}\s*', content)
        if type_match:
            exception_type = type_match.group(1).strip()
            description = content[type_match.end():].strip()
        else:
            # Try to extract type as first word
            word_match = re.match(r'^(\w+)\s+', content)
            if word_match:
                potential_type = word_match.group(1).strip()
                # Check if this looks like a type (starts with capital letter)
                if potential_type and potential_type[0].isupper():
                    exception_type = potential_type
                    description = content[word_match.end():].strip()

        # Remove leading dash if present
        if description.startswith('-'):
            description = description[1:].strip()

        return ExceptionDoc(
            type=exception_type,
            description=description or "No description"
        )


class YARDDocParser(DocParser):
    """
    Parser for Ruby YARD documentation comments.

    Parses YARD-structured comments and extracts:
    - Description (summary)
    - @param name [Type] description
    - @return [Type] description
    - @raise [ExceptionType] description
    - @yield [Type] description
    - @option hash [Type] :key description
    - @example code
    - @see reference
    - @deprecated message
    """

    def parse(self, doc_text: str) -> Optional[AnyDocumentation]:
        """
        Parse YARD documentation comment.

        Args:
            doc_text: Raw YARD comment text

        Returns:
            StructuredDocumentation if tags are found, Documentation for simple
            comments, or None if no documentation
        """
        if not doc_text:
            return None

        # YARD comments are already cleaned (# prefix removed by analyzer)
        full_text = doc_text.strip()

        if not full_text:
            return None

        # Find the first @ tag to split summary from tags
        tag_match = re.search(r'^@', full_text, re.MULTILINE)

        if not tag_match:
            # No tags found, return simple Documentation
            return Documentation(summary=full_text)

        # Split into summary and tags sections
        summary = full_text[:tag_match.start()].strip()
        tags_section = full_text[tag_match.start():].strip()

        # Parse tags
        parameters, returns, exceptions, examples, see_also, deprecated = self._parse_yard_tags(tags_section)

        # Return StructuredDocumentation if we have structured content
        if parameters or returns or exceptions or examples or see_also or deprecated:
            return StructuredDocumentation(
                summary=summary or "No description",
                details=None,
                parameters=parameters,
                returns=returns,
                exceptions=exceptions,
                examples=examples,
                see_also=see_also,
                deprecated=deprecated
            )

        # Otherwise return simple Documentation
        return Documentation(summary=summary or "No description")

    def _parse_yard_tags(self, tags_section: str):
        """Parse YARD tags section."""
        parameters: Dict[str, ParameterDoc] = {}
        returns = None
        exceptions = []
        examples = []
        see_also = []
        deprecated = None

        # Split tags section into individual tags
        tag_pattern = re.compile(r'^@(\w+)', re.MULTILINE)
        tag_positions = [(m.start(), m.group(1)) for m in tag_pattern.finditer(tags_section)]

        for i, (start_pos, tag_name) in enumerate(tag_positions):
            # Get the end position (start of next tag or end of string)
            end_pos = tag_positions[i + 1][0] if i + 1 < len(tag_positions) else len(tags_section)
            tag_content = tags_section[start_pos:end_pos].strip()

            # Remove the @tagname from the beginning
            tag_content = tag_content[len(tag_name) + 1:].strip()

            # Parse different tag types
            if tag_name == 'param':
                param_doc = self._parse_param_tag(tag_content)
                if param_doc:
                    parameters[param_doc.name] = param_doc
            elif tag_name in ('return', 'returns'):
                returns = self._parse_return_tag(tag_content)
            elif tag_name in ('raise', 'raises'):
                exception_doc = self._parse_exception_tag(tag_content)
                if exception_doc:
                    exceptions.append(exception_doc)
            elif tag_name == 'option':
                # @option hash [Type] :key description
                option_doc = self._parse_option_tag(tag_content)
                if option_doc:
                    parameters[option_doc.name] = option_doc
            elif tag_name == 'deprecated':
                deprecated = tag_content if tag_content else "This element is deprecated"
            elif tag_name == 'example':
                if tag_content:
                    examples.append(tag_content)
            elif tag_name == 'see':
                if tag_content:
                    see_also.append(tag_content)

        return parameters, returns, exceptions, examples, see_also, deprecated

    def _parse_param_tag(self, content: str) -> Optional[ParameterDoc]:
        """
        Parse @param tag.

        Format: name [Type] description
        """
        if not content:
            return None

        # Pattern: name [Type] description
        match = re.match(r'(\w+)\s+\[([^\]]+)\]\s*(.*)', content)
        if match:
            param_name = match.group(1)
            param_type = match.group(2).strip()
            description = match.group(3).strip()

            return ParameterDoc(
                name=param_name,
                type=param_type,
                description=description or "No description"
            )

        # Fallback: name description (no type)
        match = re.match(r'(\w+)\s+(.*)', content)
        if match:
            return ParameterDoc(
                name=match.group(1),
                description=match.group(2).strip() or "No description"
            )

        return None

    def _parse_return_tag(self, content: str) -> Optional[ReturnDoc]:
        """
        Parse @return tag.

        Format: [Type] description
        """
        if not content:
            return None

        # Pattern: [Type] description
        match = re.match(r'\[([^\]]+)\]\s*(.*)', content)
        if match:
            return_type = match.group(1).strip()
            description = match.group(2).strip()

            return ReturnDoc(
                type=return_type,
                description=description or "No description"
            )

        # Fallback: just description (no type)
        return ReturnDoc(description=content)

    def _parse_exception_tag(self, content: str) -> Optional[ExceptionDoc]:
        """
        Parse @raise tag.

        Format: [ExceptionType] description
        """
        if not content:
            return None

        # Pattern: [ExceptionType] description
        match = re.match(r'\[([^\]]+)\]\s*(.*)', content)
        if match:
            exception_type = match.group(1).strip()
            description = match.group(2).strip()

            return ExceptionDoc(
                type=exception_type,
                description=description or "No description"
            )

        # Fallback: just description
        return ExceptionDoc(
            type="Exception",
            description=content
        )

    def _parse_option_tag(self, content: str) -> Optional[ParameterDoc]:
        """
        Parse @option tag.

        Format: hash [Type] :key description
        """
        if not content:
            return None

        # Pattern: hash [Type] :key description
        match = re.match(r'\w+\s+\[([^\]]+)\]\s+:(\w+)\s*(.*)', content)
        if match:
            option_type = match.group(1).strip()
            option_key = match.group(2)
            description = match.group(3).strip()

            return ParameterDoc(
                name=option_key,
                type=option_type,
                description=description or "No description"
            )

        return None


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
