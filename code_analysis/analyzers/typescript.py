"""
Analyzer for TypeScript source files.
"""

from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.ast_parser import get_ast_parser
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics
)

from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)

class TypeScriptAnalyzer(JavaScriptAnalyzer):
    """
    Analyzer for TypeScript source files.
    Extends JavaScriptAnalyzer since TypeScript is a superset of JavaScript.
    """

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        parser = get_ast_parser("typescript")
        tree = parser.parse(self.code)
        root = tree
        classes = self.extract_classes(root)
        functions = self.extract_functions(root)
        file_metrics = calculate_metrics(self.code)
        file_code_smells = detect_code_smells(self.code, language="typescript")
        for cls in classes:
            for method in cls.methods:
                method.metrics = calculate_metrics(method.signature)
        for func in functions:
            func.metrics = calculate_metrics(func.signature)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="typescript",
            classes=classes,
            functions=functions,
            dependencies=self.extract_dependencies(),
            metrics=file_metrics,
            code_smells=file_code_smells,
            errors=[],
        )

    def extract_class_info(self, node, siblings, idx):
        """
        Extract class information from a class declaration node.
        Extends JavaScript class extraction to handle TypeScript-specific features.
        """
        class_info = super().extract_class_info(node, siblings, idx)

        # Add TypeScript-specific features
        generics = []
        for child in node.children:
            if child.type == "type_parameters":
                for param in child.children:
                    if param.type == "type_parameter":
                        generics.append(self.get_text(param))

        class_info.generics = generics if generics else None
        return class_info

    def extract_function_info(self, node, siblings, idx):
        """
        Extract function information from a function declaration node.
        Extends JavaScript function extraction to handle TypeScript-specific features.
        """
        func_info = super().extract_function_info(node, siblings, idx)

        # Add TypeScript-specific features like return type
        for child in node.children:
            if child.type == "type_annotation":
                func_info.return_type = self.get_text(child.children[1])  # Skip the colon

        return func_info

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function declaration node.
        Extends JavaScript parameter extraction to handle TypeScript-specific features.
        """
        params = []
        for child in node.children:
            if child.type == "required_parameter":
                param_name = None
                param_type = None
                for pchild in child.children:
                    if pchild.type == "identifier":
                        param_name = self.get_text(pchild)
                    elif pchild.type == "type_annotation":
                        param_type = self.get_text(pchild.children[1])  # Skip the colon
                if param_name:
                    params.append(MethodParameter(name=param_name, type=param_type))
        return params

    def extract_dependencies(self) -> list:
        """
        Extract import dependencies from the code.
        Extends JavaScript dependency extraction to handle TypeScript-specific imports.
        """
        deps = super().extract_dependencies()

        # Add TypeScript-specific imports (type imports)
        parser = get_ast_parser("typescript")
        tree = parser.parse(self.code)
        for node in tree.root_node.children:
            if node.type == "import_type":
                for child in node.children:
                    if child.type == "string":
                        deps.append(self.get_text(child).strip('"\''))
        return deps