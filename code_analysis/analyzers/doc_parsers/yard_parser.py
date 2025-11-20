"""
Ruby YARD documentation parser.

This module provides the YARDDocParser for parsing Ruby YARD-style comments.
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
