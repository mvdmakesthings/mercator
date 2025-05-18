"""
Test for AnalyzerRegistry registration and retrieval.
"""

from code_analysis.registry import AnalyzerRegistry
from code_analysis.analyzers.csharp import CSharpAnalyzer

def test_registry_returns_correct_analyzer():
    """
    Ensure the registry returns the correct analyzer for each language.
    """
    assert AnalyzerRegistry.get_analyzer("csharp") is CSharpAnalyzer
