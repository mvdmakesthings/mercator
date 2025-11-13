"""
Integration tests for Python docstring parsing in the analyzer.

Tests that the Python analyzer correctly uses the docstring parser
to extract structured documentation.
"""

import pytest

from code_analysis.analyzers.python import PythonAnalyzer
from code_analysis.models import StructuredDocumentation


class TestGoogleStyleIntegration:
    """Tests for Google-style docstrings in the analyzer."""

    def test_simple_google_function(self):
        """Test parsing a simple Google-style function."""
        code = '''
def greet(name: str) -> str:
    """
    Greet a person by name.

    Args:
        name: The person's name

    Returns:
        A greeting message
    """
    return f"Hello, {name}!"
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        assert len(result.functions) == 1
        func = result.functions[0]

        assert func.name == "greet"
        assert isinstance(func.doc, StructuredDocumentation)
        assert "Greet a person by name" in func.doc.summary

        # Check parameter docs
        assert "name" in func.doc.parameters
        assert func.doc.parameters["name"].type == "str"  # From AST
        assert "person's name" in func.doc.parameters["name"].description

        # Check returns
        assert func.doc.returns is not None
        assert func.doc.returns.type == "str"  # From AST
        assert "greeting message" in func.doc.returns.description


class TestNumPyStyleIntegration:
    """Tests for NumPy-style docstrings in the analyzer."""

    def test_simple_numpy_function(self):
        """Test parsing a simple NumPy-style function."""
        code = '''
def calculate(x: int, y: int) -> int:
    """
    Calculate sum of two numbers.

    Parameters
    ----------
    x : int
        First number
    y : int
        Second number

    Returns
    -------
    int
        The sum
    """
    return x + y
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        assert len(result.functions) == 1
        func = result.functions[0]

        assert func.name == "calculate"
        assert isinstance(func.doc, StructuredDocumentation)

        # Check parameters
        assert "x" in func.doc.parameters
        assert "y" in func.doc.parameters
        assert func.doc.parameters["x"].type == "int"
        assert func.doc.parameters["y"].type == "int"

        # Check returns
        assert func.doc.returns is not None
        assert func.doc.returns.type == "int"


class TestReSTStyleIntegration:
    """Tests for reStructuredText docstrings in the analyzer."""

    def test_simple_rest_function(self):
        """Test parsing a simple reST function."""
        code = '''
def process(data: list) -> dict:
    """
    Process data and return results.

    :param data: Input data list
    :type data: list
    :returns: Processed results
    :rtype: dict
    """
    return {"processed": len(data)}
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        assert len(result.functions) == 1
        func = result.functions[0]

        assert func.name == "process"
        assert isinstance(func.doc, StructuredDocumentation)

        # Check parameters
        assert "data" in func.doc.parameters
        assert func.doc.parameters["data"].type == "list"

        # Check returns
        assert func.doc.returns is not None
        assert func.doc.returns.type == "dict"


class TestTypeHintMerging:
    """Tests for merging AST type hints with docstring types."""

    def test_ast_types_preferred_over_docstring(self):
        """Test that AST type hints are preferred over docstring types."""
        code = '''
def func(value: int) -> str:
    """
    Test function.

    Args:
        value (str): Some value  # Docstring says str, but AST says int

    Returns:
        str: Result
    """
    return str(value)
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        func = result.functions[0]
        # AST type (int) should override docstring type (str)
        assert func.doc.parameters["value"].type == "int"
        assert func.doc.returns.type == "str"

    def test_docstring_types_used_when_no_ast_hints(self):
        """Test that docstring types are used when AST has no hints."""
        code = '''
def func(value):
    """
    Test function.

    Args:
        value (int): Some value

    Returns:
        str: Result
    """
    return str(value)
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        func = result.functions[0]
        # Docstring type should be used since AST has no hints
        assert func.doc.parameters["value"].type == "int"
        assert func.doc.returns.type == "str"


class TestClassDocstrings:
    """Tests for class-level docstrings."""

    def test_class_with_google_docstring(self):
        """Test class with Google-style docstring."""
        code = '''
class DataProcessor:
    """
    Process data with various operations.

    This class provides data processing capabilities.
    """

    def __init__(self, data: list):
        """
        Initialize processor.

        Args:
            data: Initial data

        Raises:
            ValueError: If data is invalid
        """
        self.data = data
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        assert len(result.classes) == 1
        cls = result.classes[0]

        assert cls.name == "DataProcessor"
        # Class docstring is plain (no structured sections)
        assert cls.doc is not None
        assert "Process data" in cls.doc.summary

        # Check __init__ method has structured docs
        init_method = next(m for m in cls.methods if m.name == "__init__")
        assert isinstance(init_method.doc, StructuredDocumentation)
        assert "data" in init_method.doc.parameters
        assert init_method.doc.parameters["data"].type == "list"
        assert len(init_method.doc.exceptions) == 1
        assert init_method.doc.exceptions[0].type == "ValueError"


class TestPlainDocstrings:
    """Tests for plain (unstructured) docstrings."""

    def test_plain_docstring_returns_documentation(self):
        """Test that plain docstrings return Documentation, not StructuredDocumentation."""
        code = '''
def simple():
    """Just a simple description."""
    pass
'''
        analyzer = PythonAnalyzer('test.py', code)
        result = analyzer.analyze()

        func = result.functions[0]
        # Plain docstrings should not return StructuredDocumentation
        assert func.doc is not None
        assert not isinstance(func.doc, StructuredDocumentation)
        assert "simple description" in func.doc.summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
