"""
C# XML documentation parser.

This module provides the XMLDocParser for parsing C# XML documentation comments (///).
"""

import logging
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional
from xml.etree.ElementTree import ParseError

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
