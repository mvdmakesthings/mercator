"""
Analyzer for Ruby source files.
"""

from typing import List, Any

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

    def get_language(self) -> str:
        return "ruby"

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        root = self.ast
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

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        classes = []
        for node, siblings, idx, parent in self.walk_ast(root):
            if node.type == "class":
                classes.append(self.extract_class_info(node, siblings, idx))
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method definition nodes.
        This includes the method name, parameters, and doc comments.
        """
        functions = []
        for node, siblings, idx, parent in self.walk_ast(root):
            if node.type == "method" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def is_class_child(self, node: Any) -> bool:
        """Check if a node is a direct child of a class definition."""
        current = node
        while current.parent:
            if current.parent.type == "class":
                return True
            current = current.parent
        return False

    def extract_class_info(self, node: Any, siblings: List[Any], idx: int) -> ClassInfo:
        """
        Extract class information from a class definition node.
        """
        class_name = ""
        methods = []
        fields = []

        # Get class name from constant path node
        for child in node.named_children:
            if child.type == "constant_path":
                class_name = child.text.decode('utf-8')
                break

        # Get doc comment
        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        # Extract methods and fields from class body
        for m_idx, child in enumerate(node.named_children):
            if child.type == "method":
                methods.append(self.extract_function_info(child, node.named_children, m_idx))
            elif child.type == "instance_variable":
                fields.append(self.extract_field_info(child))

        return ClassInfo(
            name=class_name,
            methods=methods,
            fields=fields,
            doc=doc,
        )

    def extract_field_info(self, node: Any) -> FieldInfo:
        """Extract field information from an instance variable node."""
        name = node.text.decode('utf-8')
        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        return FieldInfo(
            name=name,
            type=None,  # Ruby is dynamically typed
            doc=doc,
        )

    def extract_function_info(self, node: Any, siblings: List[Any], idx: int) -> FunctionInfo:
        """
        Extract function information from a method definition node.
        """
        func_name = ""
        parameters = []

        # Get method name
        for child in node.named_children:
            if child.type == "identifier":
                func_name = child.text.decode('utf-8')
                break

        # Get parameters from parameters list
        for child in node.named_children:
            if child.type == "method_parameters":
                for param in child.named_children:
                    if param.type == "identifier":
                        parameters.append(MethodParameter(
                            name=param.text.decode('utf-8'),
                            type=None,  # Ruby is dynamically typed
                        ))

        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        return FunctionInfo(
            name=func_name,
            parameters=parameters,
            doc=doc,
            signature=node.text.decode('utf-8'),
            metrics={},  # Metrics will be calculated later in analyze()
        )

    def get_doc_comment(self, node: Any) -> str:
        """Get documentation comment for a node."""
        # Look for Ruby hash-style comments above the node
        comments = []
        current = node.prev_sibling
        while current and current.type == "comment":
            content = current.text.decode('utf-8').strip('# ')
            comments.insert(0, content)
            current = current.prev_sibling
        return '\n'.join(comments) if comments else ""

    def get_class_node_types(self) -> list:
        """Return Ruby class node types."""
        return ["class"]