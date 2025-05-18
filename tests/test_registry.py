"""
Test for AnalyzerRegistry registration and retrieval.
"""

from code_analysis.registry import AnalyzerRegistry
from code_analysis.analyzers.python import PythonAnalyzer
from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.analyzers.ruby import RubyAnalyzer

def test_registry_returns_correct_analyzer():
    """
    Ensure the registry returns the correct analyzer for each language.
    """
    assert AnalyzerRegistry.get_analyzer("python") is PythonAnalyzer
    assert AnalyzerRegistry.get_analyzer("javascript") is JavaScriptAnalyzer
    assert AnalyzerRegistry.get_analyzer("typescript") is JavaScriptAnalyzer
    assert AnalyzerRegistry.get_analyzer("csharp") is CSharpAnalyzer
    assert AnalyzerRegistry.get_analyzer("ruby") is RubyAnalyzer
