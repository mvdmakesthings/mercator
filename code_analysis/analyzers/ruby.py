"""
Analyzer for Ruby source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.ast_parser import get_ast_parser
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)


class RubyAnalyzer(BaseAnalyzer):
    """
    Analyzer for Ruby source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def __init__(self, filepath: str, code: str):
        super().__init__(filepath, code)

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        parser = get_ast_parser("ruby")
        tree = parser.parse(self.code)
        root = tree
        classes = self.extract_classes(root)
        functions = self.extract_functions(root)
        file_metrics = calculate_metrics(self.code)
        file_code_smells = detect_code_smells(self.code, language="ruby")
        for cls in classes:
            for method in cls.methods:
                method.metrics = calculate_metrics(method.signature)
        for func in functions:
            func.metrics = calculate_metrics(func.signature)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="ruby",
            classes=classes,
            functions=functions,
            dependencies=self.extract_dependencies(),
            metrics=file_metrics,
            code_smells=file_code_smells,
            errors=[],
        )

    def extract_classes(self, root) -> list:
        """
        Extract class information from class definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, _ in self._walk_with_context(root):
            if node.type == "class":
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_functions(self, root) -> list:
        """
        Extract function information from method definition nodes.
        This includes the method name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, _ in self._walk_with_context(root):
            if node.type == "method" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_class_info(self, node, siblings, idx):
        """
        Extract class information from a class definition node.
        """
        class_name = None
        doc = self.get_preceding_comment(siblings, idx)
        methods = []
        fields = []
        base_types = []

        for child in node.children:
            if child.type == "constant":
                class_name = self.get_text(child)
            elif child.type == "superclass":
                for base in child.children:
                    if base.type == "constant":
                        base_types.append(self.get_text(base))
            elif child.type == "body":
                for m_idx, member in enumerate(child.children):
                    if member.type == "method":
                        methods.append(self.extract_function_info(member, child.children, m_idx))
                    elif member.type == "instance_variable":
                        field_name = self.get_text(member)
                        fields.append(
                            FieldInfo(
                                name=field_name,
                                type=None,  # Ruby is dynamically typed
                                doc=self.get_preceding_comment(child.children, m_idx),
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
        Extract function information from a method definition node.
        """
        func_name = None
        func_doc = self.get_preceding_comment(siblings, idx)
        parameters = []

        for child in node.children:
            if child.type == "identifier":
                func_name = self.get_text(child)
            elif child.type == "method_parameters":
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
        Get the parameters for a method definition node.
        """
        params = []
        for child in node.children:
            if child.type == "identifier":
                params.append(MethodParameter(name=self.get_text(child)))
        return params

    def extract_dependencies(self) -> list:
        """
        Extract require/require_relative dependencies from the code.
        """
        deps = []
        parser = get_ast_parser("ruby")
        tree = parser.parse(self.code)
        for node in tree.root_node.children:
            if node.type == "call":
                method = None
                arg = None
                for child in node.children:
                    if child.type == "identifier" and self.get_text(child) in ("require", "require_relative"):
                        method = self.get_text(child)
                    elif child.type == "argument_list":
                        for arg_child in child.children:
                            if arg_child.type == "string":
                                arg = self.get_text(arg_child).strip('"\'')
                if method and arg:
                    deps.append(arg)
        return deps

    def is_class_child(self, node) -> bool:
        """
        Check if a node is a child of a class definition.
        """
        parent = getattr(node, "parent", None)
        while parent:
            if parent.type == "class":
                return True
            parent = getattr(parent, "parent", None)
        return False