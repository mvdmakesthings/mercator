"""
Registry for language analyzers.
"""

from typing import Dict, Type

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.analyzers.python import PythonAnalyzer
from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.analyzers.ruby import RubyAnalyzer


class AnalyzerRegistry:
    """
    Registry for language analyzers.
    Maps language names to analyzer classes.
    """

    analyzers: Dict[str, Type[BaseAnalyzer]] = {}

    @classmethod
    def register(cls, language: str, analyzer_cls: Type[BaseAnalyzer]):
        """
        Register an analyzer class for a language.
        """
        cls.analyzers[language] = analyzer_cls

    @classmethod
    def get_analyzer(cls, language: str):
        """
        Get the analyzer class for a language.
        """
        return cls.analyzers.get(language)


# Register analyzers for all supported languages
AnalyzerRegistry.register("csharp", CSharpAnalyzer)
AnalyzerRegistry.register("c_sharp", CSharpAnalyzer)
AnalyzerRegistry.register("python", PythonAnalyzer)
AnalyzerRegistry.register("javascript", JavaScriptAnalyzer)
AnalyzerRegistry.register("typescript", TypeScriptAnalyzer)
AnalyzerRegistry.register("ruby", RubyAnalyzer)
