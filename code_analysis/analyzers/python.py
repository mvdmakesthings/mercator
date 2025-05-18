"""
Analyzer for Python source files.
Uses Tree-Sitter to parse AST and extract analysis features.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.models import FileAnalysisResult
from code_analysis.metrics import calculate_metrics
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.documentation import DocumentationExtractor
from code_analysis.extractors.class_function import ClassFunctionExtractor
from code_analysis.extractors.dependency_python import extract_python_dependencies

class PythonAnalyzer(BaseAnalyzer):
    """
    Analyzer for Python source files.
    """
    def analyze(self) -> FileAnalysisResult:
        doc_extractor = DocumentationExtractor()
        class_func_extractor = ClassFunctionExtractor()

        # Extract documentation
        doc_extractor.extract(self.code)
        # Extract classes and functions
        classes, functions = class_func_extractor.extract(self.code)
        # Extract dependencies
        dependencies = extract_python_dependencies(self.code)
        # Calculate metrics
        metrics = calculate_metrics(self.code)
        # Detect code smells
        code_smells = detect_code_smells(self.code)

        return FileAnalysisResult(
            filepath=self.filepath,
            language="python",
            dependencies=dependencies,
            classes=classes,
            functions=functions,
            metrics=metrics,
            code_smells=code_smells,
            errors=[]
        )

    def get_language(self):
        """Return the language this analyzer is for."""
        return "python"
