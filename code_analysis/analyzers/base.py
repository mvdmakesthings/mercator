"""
Base class for all language analyzers.
"""

from code_analysis.models import FileAnalysisResult

class BaseAnalyzer:
    """
    Abstract base class for all language analyzers.
    Subclasses must implement the analyze() method.
    """
    def __init__(self, filepath: str, code: str):
        self.filepath = filepath
        self.code = code

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        raise NotImplementedError

    def get_filepath(self):
        """Return the file path being analyzed."""
        return self.filepath
