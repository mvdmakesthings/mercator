"""
Unit tests for Python docstring parser.

Tests parsing of Google, NumPy, and reStructuredText docstring formats.
"""

import pytest

from code_analysis.analyzers.python_docstring_parser import (
    DocstringFormat,
    PythonDocstringParser,
)
from code_analysis.models import (
    ExceptionDoc,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)


class TestDocstringFormatDetection:
    """Tests for docstring format detection."""

    def test_detect_google_style(self):
        """Test detection of Google-style docstrings."""
        parser = PythonDocstringParser()

        google_docstring = """
        Summary line.

        Args:
            param1: Description
        """
        assert parser._detect_format(google_docstring) == DocstringFormat.GOOGLE

    def test_detect_numpy_style(self):
        """Test detection of NumPy-style docstrings."""
        parser = PythonDocstringParser()

        numpy_docstring = """
        Summary line.

        Parameters
        ----------
        param1 : str
            Description
        """
        assert parser._detect_format(numpy_docstring) == DocstringFormat.NUMPY

    def test_detect_rest_style(self):
        """Test detection of reStructuredText docstrings."""
        parser = PythonDocstringParser()

        rest_docstring = """
        Summary line.

        :param param1: Description
        :type param1: str
        """
        assert parser._detect_format(rest_docstring) == DocstringFormat.REST

    def test_detect_plain_style(self):
        """Test detection of plain text docstrings."""
        parser = PythonDocstringParser()

        plain_docstring = "Just a simple description without any structure."
        assert parser._detect_format(plain_docstring) == DocstringFormat.PLAIN


class TestGoogleStyleParser:
    """Tests for Google-style docstring parsing."""

    def test_simple_function(self):
        """Test parsing a simple Google-style docstring."""
        parser = PythonDocstringParser()

        docstring = """
        A simple function.

        Args:
            name: The name to greet

        Returns:
            A greeting message
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.summary == "A simple function."
        assert "name" in doc.parameters
        assert doc.parameters["name"].description == "The name to greet"
        assert doc.returns is not None
        assert doc.returns.description == "A greeting message"

    def test_args_with_types(self):
        """Test parsing Args section with type annotations."""
        parser = PythonDocstringParser()

        docstring = """
        Function with typed arguments.

        Args:
            count (int): Number of items
            items (List[str]): List of item names
            flag (bool): Optional flag
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.parameters) == 3

        assert doc.parameters["count"].type == "int"
        assert doc.parameters["count"].description == "Number of items"

        assert doc.parameters["items"].type == "List[str]"
        assert doc.parameters["items"].description == "List of item names"

        assert doc.parameters["flag"].type == "bool"
        assert doc.parameters["flag"].description == "Optional flag"

    def test_returns_with_type(self):
        """Test parsing Returns section with type."""
        parser = PythonDocstringParser()

        docstring = """
        Function returning typed value.

        Returns:
            dict: Dictionary containing results
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.returns is not None
        assert doc.returns.type == "dict"
        assert doc.returns.description == "Dictionary containing results"

    def test_raises_section(self):
        """Test parsing Raises section."""
        parser = PythonDocstringParser()

        docstring = """
        Function that raises exceptions.

        Raises:
            ValueError: If count is negative
            TypeError: If items is not a list
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.exceptions) == 2

        assert doc.exceptions[0].type == "ValueError"
        assert doc.exceptions[0].description == "If count is negative"

        assert doc.exceptions[1].type == "TypeError"
        assert doc.exceptions[1].description == "If items is not a list"

    def test_example_section(self):
        """Test parsing Example section."""
        parser = PythonDocstringParser()

        docstring = """
        Function with examples.

        Example:
            >>> function_call(2, 3)
            5
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.examples) == 1
        assert "function_call(2, 3)" in doc.examples[0]

    def test_multiline_descriptions(self):
        """Test parsing multiline parameter descriptions."""
        parser = PythonDocstringParser()

        docstring = """
        Function with detailed params.

        Args:
            database_url (str): The full URL to the database including
                protocol, host, port, and database name.
            timeout (int): Maximum time in seconds to wait for
                connection.
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert "database_url" in doc.parameters
        assert "protocol" in doc.parameters["database_url"].description
        assert "timeout" in doc.parameters
        assert "Maximum time" in doc.parameters["timeout"].description

    def test_notes_section(self):
        """Test parsing Notes section."""
        parser = PythonDocstringParser()

        docstring = """
        Function with notes.

        Note:
            This is an important note about the function.
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.notes is not None
        assert "important note" in doc.notes

    def test_detailed_description(self):
        """Test parsing detailed description before sections."""
        parser = PythonDocstringParser()

        docstring = """
        Short summary.

        This is a longer detailed description that
        spans multiple lines.

        Args:
            param: A parameter
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.summary == "Short summary."
        assert doc.details is not None
        assert "longer detailed description" in doc.details


class TestNumPyStyleParser:
    """Tests for NumPy-style docstring parsing."""

    def test_simple_function(self):
        """Test parsing a simple NumPy-style docstring."""
        parser = PythonDocstringParser()

        docstring = """
        A simple function.

        Parameters
        ----------
        name : str
            The name to greet

        Returns
        -------
        str
            A greeting message
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.summary == "A simple function."
        assert "name" in doc.parameters
        assert doc.parameters["name"].type == "str"
        assert doc.parameters["name"].description == "The name to greet"
        assert doc.returns is not None
        assert doc.returns.type == "str"
        assert doc.returns.description == "A greeting message"

    def test_parameters_with_optional(self):
        """Test parsing Parameters with optional marker."""
        parser = PythonDocstringParser()

        docstring = """
        Function with optional parameters.

        Parameters
        ----------
        count : int
            Number of items
        flag : bool, optional
            Optional processing flag
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.parameters) == 2

        assert doc.parameters["count"].optional is False
        assert doc.parameters["flag"].optional is True
        assert doc.parameters["flag"].type == "bool"

    def test_raises_section(self):
        """Test parsing Raises section."""
        parser = PythonDocstringParser()

        docstring = """
        Function that raises exceptions.

        Raises
        ------
        ValueError
            If count is negative
        TypeError
            If items is not a list
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.exceptions) == 2

        assert doc.exceptions[0].type == "ValueError"
        assert doc.exceptions[0].description == "If count is negative"

        assert doc.exceptions[1].type == "TypeError"
        assert doc.exceptions[1].description == "If items is not a list"

    def test_examples_section(self):
        """Test parsing Examples section."""
        parser = PythonDocstringParser()

        docstring = """
        Function with examples.

        Examples
        --------
        >>> calculate(2, 3)
        5
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.examples) == 1
        assert "calculate(2, 3)" in doc.examples[0]

    def test_multiline_parameter_descriptions(self):
        """Test parsing multiline parameter descriptions."""
        parser = PythonDocstringParser()

        docstring = """
        Function with detailed parameters.

        Parameters
        ----------
        data : np.ndarray
            Input array containing numerical data.
            Can be multi-dimensional.
        axis : int, optional
            Axis along which statistics are computed.
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert "data" in doc.parameters
        assert "multi-dimensional" in doc.parameters["data"].description
        assert "axis" in doc.parameters
        assert "statistics" in doc.parameters["axis"].description

    def test_notes_section(self):
        """Test parsing Notes section."""
        parser = PythonDocstringParser()

        docstring = """
        Function with notes.

        Notes
        -----
        This function uses optimized algorithms for efficiency.
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.notes is not None
        assert "optimized algorithms" in doc.notes


class TestReSTStyleParser:
    """Tests for reStructuredText docstring parsing."""

    def test_simple_function(self):
        """Test parsing a simple reST docstring."""
        parser = PythonDocstringParser()

        docstring = """
        A simple function.

        :param name: The name to greet
        :type name: str
        :returns: A greeting message
        :rtype: str
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.summary == "A simple function."
        assert "name" in doc.parameters
        assert doc.parameters["name"].type == "str"
        assert doc.parameters["name"].description == "The name to greet"
        assert doc.returns is not None
        assert doc.returns.type == "str"
        assert doc.returns.description == "A greeting message"

    def test_parameters_without_types(self):
        """Test parsing parameters without separate type fields."""
        parser = PythonDocstringParser()

        docstring = """
        Function with simple params.

        :param name: The name parameter
        :param count: The count parameter
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.parameters) == 2
        assert "name" in doc.parameters
        assert "count" in doc.parameters

    def test_raises_section(self):
        """Test parsing raises fields."""
        parser = PythonDocstringParser()

        docstring = """
        Function that raises exceptions.

        :raises ValueError: If count is negative
        :raises TypeError: If items is not a list
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.exceptions) == 2

        assert doc.exceptions[0].type == "ValueError"
        assert doc.exceptions[0].description == "If count is negative"

        assert doc.exceptions[1].type == "TypeError"
        assert doc.exceptions[1].description == "If items is not a list"

    def test_mixed_param_and_type(self):
        """Test parsing with param and type fields."""
        parser = PythonDocstringParser()

        docstring = """
        Function with typed params.

        :param count: Number of items
        :type count: int
        :param items: List of items
        :type items: List[str]
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert len(doc.parameters) == 2

        assert doc.parameters["count"].type == "int"
        assert doc.parameters["count"].description == "Number of items"

        assert doc.parameters["items"].type == "List[str]"
        assert doc.parameters["items"].description == "List of items"

    def test_detailed_description(self):
        """Test parsing detailed description."""
        parser = PythonDocstringParser()

        docstring = """
        Short summary.

        This is a longer detailed description
        that spans multiple lines.

        :param value: A parameter
        :type value: str
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        assert doc.summary == "Short summary."
        assert doc.details is not None
        assert "longer detailed description" in doc.details


class TestPlainDocstrings:
    """Tests for plain text docstrings (should return None)."""

    def test_simple_plain_text(self):
        """Test that plain text returns None."""
        parser = PythonDocstringParser()

        docstring = "Just a simple description."
        doc = parser.parse(docstring)
        assert doc is None

    def test_multiline_plain_text(self):
        """Test that multiline plain text returns None."""
        parser = PythonDocstringParser()

        docstring = """
        This is a longer description
        that spans multiple lines
        but has no structure.
        """
        doc = parser.parse(docstring)
        assert doc is None


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_docstring(self):
        """Test parsing empty docstring."""
        parser = PythonDocstringParser()
        assert parser.parse("") is None
        assert parser.parse("   ") is None

    def test_none_docstring(self):
        """Test parsing None docstring."""
        parser = PythonDocstringParser()
        assert parser.parse(None) is None

    def test_incomplete_google_section(self):
        """Test Google-style with section but no content."""
        parser = PythonDocstringParser()

        docstring = """
        Summary.

        Args:

        Returns:
            Something
        """

        doc = parser.parse(docstring)
        # Should still parse successfully
        assert isinstance(doc, StructuredDocumentation)
        assert doc.returns is not None

    def test_malformed_numpy_underline(self):
        """Test NumPy-style with incorrect underline."""
        parser = PythonDocstringParser()

        docstring = """
        Summary.

        Parameters
        ===  # Wrong underline character

        name : str
            Description
        """

        # Should not be detected as NumPy style
        doc = parser.parse(docstring)
        # Will likely be plain or detect differently
        # Just verify it doesn't crash
        assert doc is None or isinstance(doc, StructuredDocumentation)

    def test_mixed_formats(self):
        """Test docstring with mixed format signals."""
        parser = PythonDocstringParser()

        # Has both Google and reST markers - reST should win
        docstring = """
        Summary.

        :param x: First param
        Args:
            y: Second param
        """

        doc = parser.parse(docstring)
        assert isinstance(doc, StructuredDocumentation)
        # reST format should be detected first
        assert "x" in doc.parameters


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
