"""
JavaScript/TypeScript JSDoc documentation parser.

This module provides the JSDocParser for parsing JSDoc/TSDoc-style comments.
"""

import logging
import re
from typing import Dict, List, Optional

from code_analysis.analyzers.doc_parsers.base import DocParser
from code_analysis.models import (
    AnyDocumentation,
    Documentation,
    ExceptionDoc,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)

logger = logging.getLogger(__name__)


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
