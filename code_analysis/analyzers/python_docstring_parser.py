"""
Parser for Python docstrings in multiple formats.

Supports Google, NumPy, and reStructuredText (reST) docstring formats.
"""

import re
from enum import Enum
from typing import Dict, List, Optional

from code_analysis.models import (
    ExceptionDoc,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)


class DocstringFormat(Enum):
    """Enum representing supported docstring formats."""

    GOOGLE = "google"
    NUMPY = "numpy"
    REST = "rest"
    PLAIN = "plain"


class PythonDocstringParser:
    """
    Parser for Python docstrings supporting multiple formats.

    Automatically detects and parses Google, NumPy, and reStructuredText
    docstring formats, extracting structured documentation.
    """

    # Google style section headers
    GOOGLE_SECTIONS = {
        "Args:", "Arguments:",
        "Returns:", "Return:",
        "Yields:", "Yield:",
        "Raises:", "Raise:",
        "Example:", "Examples:",
        "Note:", "Notes:",
        "Warning:", "Warnings:",
        "See Also:", "References:",
        "Attributes:",
    }

    # NumPy style section headers (with underlines)
    NUMPY_SECTIONS = {
        "Parameters", "Returns", "Yields", "Raises",
        "Examples", "Notes", "Warnings", "See Also",
        "References", "Attributes",
    }

    # reStructuredText field patterns
    REST_PARAM_PATTERN = re.compile(r":param\s+(\w+):\s*(.*)", re.IGNORECASE)
    REST_TYPE_PATTERN = re.compile(r":type\s+(\w+):\s*(.*)", re.IGNORECASE)
    REST_RETURNS_PATTERN = re.compile(r":returns?:\s*(.*)", re.IGNORECASE)
    REST_RTYPE_PATTERN = re.compile(r":rtype:\s*(.*)", re.IGNORECASE)
    REST_RAISES_PATTERN = re.compile(r":raises?\s+(\w+):\s*(.*)", re.IGNORECASE)

    def parse(self, docstring: str) -> Optional[StructuredDocumentation]:
        """
        Parse a docstring and extract structured documentation.

        Automatically detects the docstring format and uses the appropriate parser.

        Args:
            docstring: Raw docstring text (without quotes)

        Returns:
            StructuredDocumentation if structured format detected, None otherwise
        """
        if not docstring or not docstring.strip():
            return None

        docstring = docstring.strip()
        doc_format = self._detect_format(docstring)

        if doc_format == DocstringFormat.GOOGLE:
            return self._parse_google(docstring)
        elif doc_format == DocstringFormat.NUMPY:
            return self._parse_numpy(docstring)
        elif doc_format == DocstringFormat.REST:
            return self._parse_rest(docstring)

        # Plain text docstring - not structured
        return None

    def _detect_format(self, docstring: str) -> DocstringFormat:
        """
        Detect the format of a docstring.

        Args:
            docstring: Raw docstring text

        Returns:
            Detected DocstringFormat
        """
        lines = docstring.split("\n")

        # Check for reStructuredText field lists
        if any(self.REST_PARAM_PATTERN.match(line.strip()) or
               self.REST_RETURNS_PATTERN.match(line.strip()) or
               self.REST_RAISES_PATTERN.match(line.strip())
               for line in lines):
            return DocstringFormat.REST

        # Check for Google style sections
        if any(line.strip() in self.GOOGLE_SECTIONS for line in lines):
            return DocstringFormat.GOOGLE

        # Check for NumPy style sections (header followed by dashes)
        for i, line in enumerate(lines[:-1]):
            if line.strip() in self.NUMPY_SECTIONS:
                next_line = lines[i + 1].strip()
                if next_line and all(c == "-" for c in next_line):
                    return DocstringFormat.NUMPY

        return DocstringFormat.PLAIN

    def _parse_google(self, docstring: str) -> Optional[StructuredDocumentation]:
        """
        Parse Google-style docstring.

        Format:
            Summary line.

            Detailed description.

            Args:
                param1 (Type): Description of param1
                param2: Description of param2

            Returns:
                Type: Description of return value

            Raises:
                ExceptionType: Description of exception

            Example:
                >>> code_example()
        """
        lines = docstring.split("\n")
        summary = None
        details = []
        parameters: Dict[str, ParameterDoc] = {}
        returns_list: List[ReturnDoc] = []  # Use list to allow mutation in helper functions
        exceptions: List[ExceptionDoc] = []
        examples: List[str] = []
        notes: List[str] = []

        current_section = None
        section_content: List[str] = []

        i = 0
        # Extract summary (first non-empty line)
        while i < len(lines):
            line = lines[i].strip()
            if line:
                summary = line
                i += 1
                break
            i += 1

        # Skip blank lines after summary
        while i < len(lines) and not lines[i].strip():
            i += 1

        # Extract details until we hit a section
        while i < len(lines):
            line = lines[i].strip()
            if line in self.GOOGLE_SECTIONS:
                break
            if line:
                details.append(line)
            i += 1

        # Process sections
        while i < len(lines):
            line = lines[i].strip()

            if line in self.GOOGLE_SECTIONS:
                # Process previous section
                if current_section:
                    self._process_google_section(
                        current_section, section_content,
                        parameters, returns_list, exceptions, examples, notes
                    )

                # Start new section
                current_section = line
                section_content = []
            elif current_section:
                section_content.append(lines[i])

            i += 1

        # Process final section
        if current_section:
            self._process_google_section(
                current_section, section_content,
                parameters, returns_list, exceptions, examples, notes
            )

        # Extract returns from list
        returns = returns_list[0] if returns_list else None

        # Build note text
        notes_text = "\n".join(notes).strip() if notes else None

        # Build structured documentation
        if parameters or returns or exceptions or examples or notes_text:
            return StructuredDocumentation(
                summary=summary or "",
                details="\n".join(details).strip() if details else None,
                parameters=parameters,
                returns=returns,
                exceptions=exceptions,
                examples=examples,
                notes=notes_text,
            )

        return None

    def _process_google_section(
        self,
        section: str,
        content: List[str],
        parameters: Dict[str, ParameterDoc],
        returns: list,  # Use list to allow mutation
        exceptions: List[ExceptionDoc],
        examples: List[str],
        notes: List[str],
    ) -> None:
        """
        Process a Google-style docstring section and populate appropriate data structures.

        Dispatches section content to specialized parsers based on section type (Args, Returns, Raises, etc.).
        Modifies the passed collections in-place to accumulate extracted documentation.

        Args:
            section: Section header name (e.g., "Args:", "Returns:")
            content: Lines of content within the section
            parameters: Dictionary to populate with parameter documentation
            returns: List to populate with return documentation (modified in-place)
            exceptions: List to populate with exception documentation
            examples: List to populate with code examples
            notes: List to populate with notes and warnings
        """
        if section in ("Args:", "Arguments:"):
            self._parse_google_args(content, parameters)
        elif section in ("Returns:", "Return:"):
            parsed_return = self._parse_google_returns(content)
            if parsed_return:
                # Clear and set the returns list
                returns.clear()
                returns.append(parsed_return)
        elif section in ("Raises:", "Raise:"):
            self._parse_google_raises(content, exceptions)
        elif section in ("Example:", "Examples:"):
            example_text = self._join_section_content(content)
            if example_text:
                examples.append(example_text)
        elif section in ("Note:", "Notes:", "Warning:", "Warnings:"):
            note_text = self._join_section_content(content)
            if note_text:
                notes.append(note_text)

    def _parse_google_args(
        self,
        content: List[str],
        parameters: Dict[str, ParameterDoc],
    ) -> None:
        """
        Parse Google-style Args section and extract parameter documentation.

        Supports both typed and untyped parameter formats:
        - name (Type): description
        - name: description

        Handles multi-line descriptions with proper indentation tracking.

        Args:
            content: Lines of content from the Args section
            parameters: Dictionary to populate with ParameterDoc objects (modified in-place)
        """
        current_param = None
        current_param_type = None
        current_desc = []

        # Find base indentation level (first non-empty line)
        base_indent = None
        for line in content:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break

        if base_indent is None:
            return

        for line in content:
            stripped = line.strip()
            if not stripped:
                continue

            # Calculate line indentation
            line_indent = len(line) - len(line.lstrip())

            # Check if this is a parameter line (at base indentation level)
            if line_indent == base_indent:
                # Save previous parameter
                if current_param:
                    parameters[current_param] = ParameterDoc(
                        name=current_param,
                        type=current_param_type,
                        description=" ".join(current_desc).strip(),
                    )

                # Parse new parameter
                # Format: "name (Type): description" or "name: description"
                match = re.match(r"(\w+)\s*(?:\(([^)]+)\))?\s*:\s*(.*)", stripped)
                if match:
                    current_param = match.group(1)
                    current_param_type = match.group(2)
                    desc = match.group(3)
                    current_desc = [desc] if desc else []
            elif current_param and line_indent > base_indent:
                # Continuation of description (more indented)
                current_desc.append(stripped)

        # Save final parameter
        if current_param:
            parameters[current_param] = ParameterDoc(
                name=current_param,
                type=current_param_type,
                description=" ".join(current_desc).strip(),
            )

    def _parse_google_returns(self, content: List[str]) -> Optional[ReturnDoc]:
        """
        Parse Google-style Returns section and extract return documentation.

        Supports both typed and untyped return formats:
        - Type: description
        - description only

        Args:
            content: Lines of content from the Returns section

        Returns:
            ReturnDoc object with type and description, or None if empty
        """
        text = self._join_section_content(content).strip()
        if not text:
            return None

        # Format: "Type: description" or just "description"
        # Match type starting with capital letter or lowercase (for dict, list, etc.)
        match = re.match(r"([\w\[\]]+)\s*:\s*(.*)", text, re.DOTALL)
        if match:
            return ReturnDoc(
                type=match.group(1),
                description=match.group(2).strip(),
            )
        else:
            return ReturnDoc(description=text)

    def _parse_google_raises(
        self,
        content: List[str],
        exceptions: List[ExceptionDoc],
    ) -> None:
        """
        Parse Google-style Raises section and extract exception documentation.

        Expected format:
            ExceptionType: Description of when this exception is raised

        Handles multi-line descriptions with proper indentation tracking.

        Args:
            content: Lines of content from the Raises section
            exceptions: List to populate with ExceptionDoc objects (modified in-place)
        """
        current_exception = None
        current_desc = []

        # Find base indentation level (first non-empty line)
        base_indent = None
        for line in content:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break

        if base_indent is None:
            return

        for line in content:
            stripped = line.strip()
            if not stripped:
                continue

            # Calculate line indentation
            line_indent = len(line) - len(line.lstrip())

            # Check if this is an exception line (at base indentation)
            if line_indent == base_indent:
                # Save previous exception
                if current_exception:
                    exceptions.append(ExceptionDoc(
                        type=current_exception,
                        description=" ".join(current_desc).strip(),
                    ))

                # Parse new exception
                # Format: "ExceptionType: description"
                match = re.match(r"(\w+)\s*:\s*(.*)", stripped)
                if match:
                    current_exception = match.group(1)
                    desc = match.group(2)
                    current_desc = [desc] if desc else []
            elif current_exception and line_indent > base_indent:
                # Continuation of description
                current_desc.append(stripped)

        # Save final exception
        if current_exception:
            exceptions.append(ExceptionDoc(
                type=current_exception,
                description=" ".join(current_desc).strip(),
            ))

    def _parse_numpy(self, docstring: str) -> Optional[StructuredDocumentation]:
        """
        Parse NumPy-style docstring.

        Format:
            Summary line.

            Detailed description.

            Parameters
            ----------
            param1 : Type
                Description of param1
            param2 : Type, optional
                Description of param2

            Returns
            -------
            Type
                Description of return value

            Raises
            ------
            ExceptionType
                Description of exception
        """
        lines = docstring.split("\n")
        summary = None
        details = []
        parameters: Dict[str, ParameterDoc] = {}
        returns_list: List[ReturnDoc] = []  # Use list to allow mutation in helper functions
        exceptions: List[ExceptionDoc] = []
        examples: List[str] = []
        notes: List[str] = []

        i = 0
        # Extract summary
        while i < len(lines):
            line = lines[i].strip()
            if line:
                summary = line
                i += 1
                break
            i += 1

        # Skip blank lines
        while i < len(lines) and not lines[i].strip():
            i += 1

        # Extract details until section
        while i < len(lines):
            line = lines[i].strip()
            # Check if this is a section header (next line should be dashes)
            if (line in self.NUMPY_SECTIONS and
                i + 1 < len(lines) and
                self._is_numpy_underline(lines[i + 1])):
                break
            if line:
                details.append(line)
            i += 1

        # Process sections
        while i < len(lines):
            line = lines[i].strip()

            # Check for section header
            if (line in self.NUMPY_SECTIONS and
                i + 1 < len(lines) and
                self._is_numpy_underline(lines[i + 1])):

                section_name = line
                i += 2  # Skip header and underline

                # Collect section content
                section_content = []
                while i < len(lines):
                    next_line = lines[i].strip()
                    # Check if we've hit the next section
                    if (next_line in self.NUMPY_SECTIONS and
                        i + 1 < len(lines) and
                        self._is_numpy_underline(lines[i + 1])):
                        break
                    section_content.append(lines[i])
                    i += 1

                # Process section
                self._process_numpy_section(
                    section_name, section_content,
                    parameters, returns_list, exceptions, examples, notes
                )
            else:
                i += 1

        # Extract returns from list
        returns = returns_list[0] if returns_list else None

        # Build note text
        notes_text = "\n".join(notes).strip() if notes else None

        # Build structured documentation
        if parameters or returns or exceptions or examples or notes_text:
            return StructuredDocumentation(
                summary=summary or "",
                details="\n".join(details).strip() if details else None,
                parameters=parameters,
                returns=returns,
                exceptions=exceptions,
                examples=examples,
                notes=notes_text,
            )

        return None

    def _is_numpy_underline(self, line: str) -> bool:
        """
        Check if a line is a NumPy-style section underline.

        NumPy docstrings use dashes (---) to underline section headers.
        This method validates that a line contains at least 3 dashes.

        Args:
            line: Line to check for underline pattern

        Returns:
            True if line is a valid NumPy underline (3+ dashes), False otherwise
        """
        stripped = line.strip()
        return len(stripped) >= 3 and all(c == "-" for c in stripped)

    def _process_numpy_section(
        self,
        section: str,
        content: List[str],
        parameters: Dict[str, ParameterDoc],
        returns_list: list,  # Use list to allow mutation
        exceptions: List[ExceptionDoc],
        examples: List[str],
        notes: List[str],
    ) -> None:
        """
        Process a NumPy-style docstring section and populate appropriate data structures.

        Dispatches section content to specialized NumPy parsers based on section type.
        Modifies the passed collections in-place to accumulate extracted documentation.

        Args:
            section: Section header name (e.g., "Parameters", "Returns")
            content: Lines of content within the section (excluding header and underline)
            parameters: Dictionary to populate with parameter documentation
            returns_list: List to populate with return documentation (modified in-place)
            exceptions: List to populate with exception documentation
            examples: List to populate with code examples
            notes: List to populate with notes and warnings
        """
        if section == "Parameters":
            self._parse_numpy_parameters(content, parameters)
        elif section == "Returns":
            parsed_return = self._parse_numpy_returns(content)
            if parsed_return:
                returns_list.clear()
                returns_list.append(parsed_return)
        elif section == "Raises":
            self._parse_numpy_raises(content, exceptions)
        elif section == "Examples":
            example_text = self._join_section_content(content)
            if example_text:
                examples.append(example_text)
        elif section in ("Notes", "Warnings"):
            note_text = self._join_section_content(content)
            if note_text:
                notes.append(note_text)

    def _parse_numpy_parameters(
        self,
        content: List[str],
        parameters: Dict[str, ParameterDoc],
    ) -> None:
        """
        Parse NumPy-style Parameters section.

        Format:
            param_name : Type
                Description of parameter
            param2 : Type, optional
                Description with default
        """
        current_param = None
        current_type = None
        current_desc: List[str] = []
        current_optional = False

        # Find base indentation level (first non-empty line)
        base_indent = None
        for line in content:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break

        if base_indent is None:
            return

        for line in content:
            # Skip empty lines
            if not line.strip():
                continue

            # Calculate line indentation
            line_indent = len(line) - len(line.lstrip())

            # Check if this is a parameter definition line (at base indentation)
            if line_indent == base_indent:
                # Save previous parameter
                if current_param:
                    parameters[current_param] = ParameterDoc(
                        name=current_param,
                        type=current_type,
                        description=" ".join(current_desc).strip(),
                        optional=current_optional,
                    )

                # Parse new parameter: "name : Type" or "name : Type, optional"
                if ":" in line:
                    name_part, type_part = line.split(":", 1)
                    current_param = name_part.strip()
                    type_str = type_part.strip()

                    # Check for optional
                    current_optional = "optional" in type_str.lower()
                    # Remove ", optional" from type
                    current_type = re.sub(r",\s*optional\s*$", "", type_str, flags=re.IGNORECASE).strip()
                    current_desc = []
            elif current_param and line_indent > base_indent:
                # Continuation of description (more indented)
                current_desc.append(line.strip())

        # Save final parameter
        if current_param:
            parameters[current_param] = ParameterDoc(
                name=current_param,
                type=current_type,
                description=" ".join(current_desc).strip(),
                optional=current_optional,
            )

    def _parse_numpy_returns(self, content: List[str]) -> Optional[ReturnDoc]:
        """
        Parse NumPy-style Returns section.

        Format:
            Type
                Description of return value
        """
        if not content:
            return None

        # Find base indentation level (first non-empty line)
        base_indent = None
        for line in content:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break

        if base_indent is None:
            return None

        # First line at base indentation is the type
        return_type = None
        description_lines = []
        found_type = False

        for line in content:
            if not line.strip():
                continue

            line_indent = len(line) - len(line.lstrip())

            if not found_type and line_indent == base_indent:
                return_type = line.strip()
                found_type = True
            elif found_type and line_indent > base_indent:
                description_lines.append(line.strip())

        description = " ".join(description_lines).strip()
        if return_type or description:
            return ReturnDoc(
                type=return_type,
                description=description,
            )

        return None

    def _parse_numpy_raises(
        self,
        content: List[str],
        exceptions: List[ExceptionDoc],
    ) -> None:
        """Parse NumPy-style Raises section."""
        current_exception = None
        current_desc: List[str] = []

        # Find base indentation level (first non-empty line)
        base_indent = None
        for line in content:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break

        if base_indent is None:
            return

        for line in content:
            # Skip empty lines
            if not line.strip():
                continue

            # Calculate line indentation
            line_indent = len(line) - len(line.lstrip())

            # Check if this is an exception definition line (at base indentation)
            if line_indent == base_indent:
                # Save previous exception
                if current_exception:
                    exceptions.append(ExceptionDoc(
                        type=current_exception,
                        description=" ".join(current_desc).strip(),
                    ))

                # New exception type
                current_exception = line.strip()
                current_desc = []
            elif current_exception and line_indent > base_indent:
                # Description (more indented)
                current_desc.append(line.strip())

        # Save final exception
        if current_exception:
            exceptions.append(ExceptionDoc(
                type=current_exception,
                description=" ".join(current_desc).strip(),
            ))

    def _parse_rest(self, docstring: str) -> Optional[StructuredDocumentation]:
        """
        Parse reStructuredText-style docstring.

        Format:
            Summary line.

            Detailed description.

            :param name: Description of parameter
            :type name: Type
            :returns: Description of return value
            :rtype: ReturnType
            :raises ExceptionType: Description of exception
        """
        lines = docstring.split("\n")
        summary = None
        details = []
        parameters: Dict[str, ParameterDoc] = {}
        param_types: Dict[str, str] = {}
        returns = None
        return_type = None
        exceptions = []

        i = 0
        # Extract summary
        while i < len(lines):
            line = lines[i].strip()
            if line and not line.startswith(":"):
                summary = line
                i += 1
                break
            i += 1

        # Extract details
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith(":"):
                break
            if line:
                details.append(line)
            i += 1

        # Process field lists
        while i < len(lines):
            line = lines[i].strip()

            # Parameter
            match = self.REST_PARAM_PATTERN.match(line)
            if match:
                param_name = match.group(1)
                param_desc = match.group(2)
                parameters[param_name] = ParameterDoc(
                    name=param_name,
                    description=param_desc,
                )
                i += 1
                continue

            # Type
            match = self.REST_TYPE_PATTERN.match(line)
            if match:
                param_name = match.group(1)
                param_type = match.group(2)
                param_types[param_name] = param_type
                i += 1
                continue

            # Returns
            match = self.REST_RETURNS_PATTERN.match(line)
            if match:
                return_desc = match.group(1)
                returns = ReturnDoc(description=return_desc)
                i += 1
                continue

            # Return type
            match = self.REST_RTYPE_PATTERN.match(line)
            if match:
                return_type = match.group(1)
                i += 1
                continue

            # Raises
            match = self.REST_RAISES_PATTERN.match(line)
            if match:
                exc_type = match.group(1)
                exc_desc = match.group(2)
                exceptions.append(ExceptionDoc(
                    type=exc_type,
                    description=exc_desc,
                ))
                i += 1
                continue

            i += 1

        # Merge types into parameters
        for param_name, param_type in param_types.items():
            if param_name in parameters:
                parameters[param_name].type = param_type

        # Set return type
        if returns and return_type:
            returns.type = return_type

        # Build structured documentation
        if parameters or returns or exceptions:
            return StructuredDocumentation(
                summary=summary or "",
                details="\n".join(details).strip() if details else None,
                parameters=parameters,
                returns=returns,
                exceptions=exceptions,
            )

        return None

    def _join_section_content(self, lines: List[str]) -> str:
        """
        Join section content lines into a single string, removing indentation.

        Strips leading/trailing whitespace from each line and joins with spaces.
        Empty lines are filtered out.

        Args:
            lines: List of lines to join

        Returns:
            Single string with all non-empty lines joined by spaces
        """
        return " ".join(line.strip() for line in lines if line.strip())
