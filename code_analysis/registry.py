from typing import Dict, Type
from code_analysis.analyzers.base import BaseAnalyzer

class AnalyzerRegistry:
    analyzers: Dict[str, Type[BaseAnalyzer]] = {}

    @classmethod
    def register(cls, language: str, analyzer_cls: Type[BaseAnalyzer]):
        cls.analyzers[language] = analyzer_cls

    @classmethod
    def get_analyzer(cls, language: str):
        return cls.analyzers.get(language)
