from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.models import FileAnalysisResult, Dependency, ClassInfo, FunctionInfo, Documentation
from code_analysis.ast_parser import ASTParser
from code_analysis.metrics import calculate_metrics
from code_analysis.code_smells import detect_code_smells
from code_analysis.extractors.documentation import DocumentationExtractor
from code_analysis.extractors.class_function import ClassFunctionExtractor

class PythonAnalyzer(BaseAnalyzer):
    """
    Analyzer for Python source files.
    Uses Tree-Sitter to parse AST and extract analysis features.
    """
    def analyze(self) -> FileAnalysisResult:
        parser = ASTParser(language="python")
        ast = parser.parse(self.code)
        doc_extractor = DocumentationExtractor()
        class_func_extractor = ClassFunctionExtractor()

        # Extract documentation
        docs = doc_extractor.extract(self.code)
        # Extract classes and functions
        classes, functions = class_func_extractor.extract(self.code)
        # Extract dependencies (stub for now)
        dependencies = []  # TODO: Implement dependency extraction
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
