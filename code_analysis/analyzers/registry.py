"""
Registry for language analyzers.
"""

from typing import Dict, Optional, Type

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.analyzers.python import PythonAnalyzer
from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.analyzers.tsx import TSXAnalyzer
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.analyzers.rdl import RDLAnalyzer

class AnalyzerRegistry:
    """
    Registry for language analyzers.
    Maps language names to analyzer classes.
    """

    analyzers: Dict[str, Type[BaseAnalyzer]] = {}

    @classmethod
    def register(cls, language: str, analyzer_cls: Type[BaseAnalyzer]) -> None:
        """
        Register an analyzer class for a language.

        Note: This method may appear as "dead code" in static analysis because:
        - It's called at module initialization time (lines 38-43 below)
        - Module-level calls don't appear in call graphs
        - But it's essential for populating the registry on import
        """
        cls.analyzers[language] = analyzer_cls

    @classmethod
    def get_analyzer(cls, language: str) -> Optional[Type[BaseAnalyzer]]:
        """
        Get the analyzer class for a language.

        Note: This method may appear as "dead code" in static analysis because:
        - It's called dynamically via the registry pattern
        - Used in core.py:133 and core.py:242 via dictionary lookup
        - Static analysis can't detect runtime dictionary access patterns
        """
        return cls.analyzers.get(language)


# Register analyzers for all supported languages
AnalyzerRegistry.register("csharp", CSharpAnalyzer)
AnalyzerRegistry.register("c_sharp", CSharpAnalyzer)
AnalyzerRegistry.register("python", PythonAnalyzer)
AnalyzerRegistry.register("javascript", JavaScriptAnalyzer)
AnalyzerRegistry.register("typescript", TypeScriptAnalyzer)
AnalyzerRegistry.register("tsx", TSXAnalyzer)
AnalyzerRegistry.register("ruby", RubyAnalyzer)
AnalyzerRegistry.register("rdl", RDLAnalyzer)
