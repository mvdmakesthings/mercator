"""
Analyzer for Python source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.ast_parser import get_ast_parser
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)
from typing import List, Optional

from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)

class PythonAnalyzer(BaseAnalyzer):
    """
    Analyzer for Python source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def __init__(self, filepath: str, code: str):
        super().__init__(filepath, code)

    def get_language(self) -> str:
        """Return the language identifier."""
        return "python"

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        parser = get_ast_parser("python")
        tree = parser.parse(self.code)
        root = tree
        classes = self.extract_classes(root)
        functions = self.extract_functions(root)
        file_metrics = calculate_metrics(self.code)
        file_code_smells = detect_code_smells(self.code, language="python")
        for cls in classes:
            for method in cls.methods:
                method.metrics = calculate_metrics(method.signature)
        for func in functions:
            func.metrics = calculate_metrics(func.signature)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="python",
            classes=classes,
            functions=functions,
            dependencies=self.extract_dependencies(),
            metrics=file_metrics,
            code_smells=file_code_smells,
            errors=[],
        )

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if node.type == "class_definition":
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from function definition nodes.
        This includes the function name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if node.type == "function_definition" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_class_info(self, node, siblings, idx):
        """
        Extract class information from a class definition node.
        """
        class_name = None
        doc = self.get_documentation(node, siblings, idx)
        methods = []
        fields = []
        base_types = []

        for child in node.children:
            if child.type == "identifier":
                class_name = self.get_text(child)
            elif child.type == "argument_list":
                for base in child.children:
                    if base.type == "identifier":
                        base_types.append(self.get_text(base))
            elif child.type == "block":
                for m_idx, member in enumerate(child.children):
                    if member.type == "function_definition":
                        methods.append(self.extract_function_info(member, child.children, m_idx))
                    elif member.type == "expression_statement":
                        # This could be a field assignment
                        if member.children and member.children[0].type == "assignment":
                            field_name = None
                            for fchild in member.children[0].children:
                                if fchild.type == "identifier":
                                    field_name = self.get_text(fchild)
                                    break
                            if field_name:
                                fields.append(
                                    FieldInfo(
                                        name=field_name,
                                        type=None,  # Python is dynamically typed
                                        doc=self.get_documentation(child.children, child.children, m_idx),
                                    )
                                )

        return ClassInfo(
            name=class_name or "",
            doc=doc,
            methods=methods,
            fields=fields or None,
            bases=base_types if base_types else None,
        )

    def extract_function_info(self, node, siblings, idx):
        """
        Extract function information from a function definition node.
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []

        for child in node.children:
            if child.type == "identifier":
                func_name = self.get_text(child)
            elif child.type == "parameters":
                parameters = self.get_parameters(child)

        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
        )

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function definition node.
        """
        params = []
        for child in node.children:
            if child.type == "identifier":
                params.append(MethodParameter(name=self.get_text(child)))
        return params

    def extract_dependencies(self) -> List[str]:
        """
        Extract import dependencies from the code.
        """
        deps = []
        ast = self.ast
        for node, _, _, _ in self.walk_ast(ast):
            if node.type == "import_statement":
                for child in node.children:
                    if child.type == "dotted_name":
                        deps.append(self.get_text(child))
            elif node.type == "import_from_statement":
                for child in node.children:
                    if child.type == "dotted_name":
                        deps.append(self.get_text(child))
        return deps

    def is_class_child(self, node) -> bool:
        """
        Check if a node is a child of a class definition.
        """
        parent = getattr(node, "parent", None)
        while parent:
            if parent.type == "class_definition":
                return True
            parent = getattr(parent, "parent", None)
        return False