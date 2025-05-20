"""Unit tests for the Mercator analyzer registry."""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.models import FileAnalysisResult
from code_analysis.registry import AnalyzerRegistry


class TestAnalyzerRegistry:
    """Test suite for the AnalyzerRegistry class."""

    def test_registry_returns_correct_analyzer(self):
        """Ensure the registry returns the correct analyzer for each language."""
        assert AnalyzerRegistry.get_analyzer("csharp") is CSharpAnalyzer

    def test_registry_returns_none_for_unknown_language(self):
        """Ensure the registry returns None for unknown languages."""
        assert AnalyzerRegistry.get_analyzer("unknown_language") is None

    def test_analyzer_registration(self):
        """Test that a new analyzer can be registered correctly."""

        # Create a test analyzer class
        class TestAnalyzer(BaseAnalyzer):
            def get_language(self) -> str:
                return "test_language"

            def extract_classes(self, root) -> list:
                return []

            def extract_functions(self, root) -> list:
                return []

            def extract_dependencies(self) -> list:
                return []

        # Register the test analyzer
        AnalyzerRegistry.register("test_language", TestAnalyzer)

        # Verify it was registered correctly
        assert AnalyzerRegistry.get_analyzer("test_language") is TestAnalyzer

        # Clean up after test
        del AnalyzerRegistry.analyzers["test_language"]
