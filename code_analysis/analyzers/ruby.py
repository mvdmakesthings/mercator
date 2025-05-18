"""
Analyzer for Ruby source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.models import FileAnalysisResult
from code_analysis.extractors.dependency_ruby import extract_ruby_dependencies

class RubyAnalyzer(BaseAnalyzer):
    """
    Analyzer for Ruby source files.
    """
    def analyze(self) -> FileAnalysisResult:
        dependencies = extract_ruby_dependencies(self.code)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="ruby",
            dependencies=dependencies,
            # ...other fields...
        )

    def get_language(self):
        """Return the language this analyzer is for."""
        return "ruby"
