"""
Analyzer for JavaScript and TypeScript source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.models import FileAnalysisResult
from code_analysis.extractors.dependency_javascript import extract_javascript_dependencies

class JavaScriptAnalyzer(BaseAnalyzer):
    """
    Analyzer for JavaScript and TypeScript source files.
    """
    def analyze(self) -> FileAnalysisResult:
        dependencies = extract_javascript_dependencies(self.code)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="javascript",
            dependencies=dependencies,
            # ...other fields...
        )

    def get_language(self):
        """Return the language this analyzer is for."""
        return "javascript"
