"""Unit tests for the DocumentationExtractor class."""
from code_analysis.extractors.documentation import DocumentationExtractor

PYTHON_SAMPLE = '''
"""Module docstring."""

class MyClass:
    """Class docstring."""
    def method(self):
        """Method docstring."""
        pass

def my_function():
    """Function docstring."""
    return 42
'''

def test_python_doc_extractor():
    """Test the DocumentationExtractor for Python code."""
    extractor = DocumentationExtractor()
    docs = extractor.extract(PYTHON_SAMPLE, language="python")
    summaries = [doc.summary for doc in docs]
    assert "Module docstring." in summaries
    assert "Class docstring." in summaries
    assert "Method docstring." in summaries
    assert "Function docstring." in summaries
