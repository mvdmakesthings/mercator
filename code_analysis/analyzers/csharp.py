"""
Analyzer for C# source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.ast_parser import get_ast_parser
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.dependency_csharp import CSharpDependencyExtractor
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


class CSharpAnalyzer(BaseAnalyzer):
    """
    Analyzer for C# source files.
    Extracts namespaces, classes, methods, and doc comments using Tree-sitter.
    """

    def __init__(self, filepath: str, code: str):
        super().__init__(filepath, code)
        self.current_namespace = None

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        parser = get_ast_parser("csharp")
        tree = parser.parse(self.code)
        root = tree
        classes = self.extract_classes(root)
        functions = self.extract_functions(root)
        dep_objs = CSharpDependencyExtractor(self.code).extract()
        # Convert Dependency objects to strings for FileAnalysisResult
        dep_strings = [str(dep.name) for dep in dep_objs]
        file_metrics = calculate_metrics(self.code)
        file_code_smells = detect_code_smells(self.code, language="csharp")
        for cls in classes:
            for method in cls.methods:
                method.metrics = calculate_metrics(method.signature)
        for func in functions:
            func.metrics = calculate_metrics(func.signature)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="csharp",
            classes=classes,
            functions=functions,
            dependencies=dep_strings,
            metrics=file_metrics,
            code_smells=file_code_smells,
            errors=[],
        )

    def extract_classes(self, root) -> list:
        """
        Extract class information from class declaration nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        
        Args:
            root: The root AST node
            
        Returns:
            List of ClassInfo objects
        """
        classes = []
        for node, siblings, idx, ns in self._walk_with_context(root):
            if node.type in (
                "class_declaration",
                "struct_declaration",
                "interface_declaration",
                "enum_declaration",
            ):
                classes.append(self.extract_class_info(node, siblings, idx, ns))
        return classes

    def extract_functions(self, root) -> list:
        """
        Extract function information from method declaration nodes.
        This includes the method name, return type, parameters, and doc comments.
        
        Args:
            root: The root AST node
            
        Returns:
            List of FunctionInfo objects
        """
        self.current_namespace = None
        functions = []
        for node, siblings, idx, _ in self._walk_with_context(root):
            if node.type == "method_declaration" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    # pylint: disable=too-many-locals,too-many-branches,too-many-statements,too-many-nested-blocks
    # amazonq-ignore-next-line
    def extract_class_info(self, node, siblings, idx, current_namespace):
        """
        Extract class information from a class declaration node.
        This includes the class name, doc comments, methods, fields, and base types.
        """
        self.current_namespace = current_namespace
        class_name = None
        doc = self.get_preceding_comment(siblings, idx)
        methods = []
        fields = []
        base_types = []
        generics = []
        kind = node.type.replace("_declaration", "")
        access = None
        is_abstract = False
        is_static = False
        is_sealed = False
        is_partial = False
        attributes = self.get_attributes(node)
        for child in node.children:
            if child.type == "identifier":
                class_name = self.get_text(child)
            if child.type == "base_list":
                for base in child.children:
                    if base.type == "identifier":
                        base_types.append(self.get_text(base))
            if child.type == "type_parameter_list":
                for g in child.children:
                    if g.type == "type_parameter":
                        generics.append(self.get_text(g))
            if child.type == "declaration_list":
                for m_idx, member in enumerate(child.children):
                    # Fields/properties
                    if member.type in ("field_declaration", "property_declaration"):
                        field_name = None
                        field_type = None
                        field_doc = self.get_preceding_comment(child.children, m_idx)
                        field_access = None
                        is_property = member.type == "property_declaration"
                        is_static = False
                        is_const = False
                        attributes_f = self.get_attributes(member)
                        for fchild in member.children:
                            if fchild.type == "identifier":
                                field_name = self.get_text(fchild)
                            if fchild.type == "type":
                                field_type = self.get_text(fchild)
                            if fchild.type == "modifier":
                                if self.get_text(fchild) == "static":
                                    is_static = True
                                if self.get_text(fchild) == "const":
                                    is_const = True
                                if self.get_text(fchild) in (
                                    "public",
                                    "private",
                                    "protected",
                                    "internal",
                                ):
                                    field_access = self.get_text(fchild)
                        fields.append(
                            FieldInfo(
                                name=field_name or "",
                                type=field_type,
                                doc=field_doc,
                                access=field_access,
                                is_property=is_property,
                                is_static=is_static,
                                is_const=is_const,
                                attributes=attributes_f or None,
                            )
                        )
                    # Methods
                    if member.type == "method_declaration":
                        methods.append(
                            self.extract_function_info(member, child.children, m_idx)
                        )
        # Class-level modifiers
        for child in node.children:
            if child.type == "modifier":
                mod = self.get_text(child)
                if mod == "abstract":
                    is_abstract = True
                if mod == "static":
                    is_static = True
                if mod == "sealed":
                    is_sealed = True
                if mod == "partial":
                    is_partial = True
                if mod in ("public", "private", "protected", "internal"):
                    access = mod
        return ClassInfo(
            name=class_name or "",
            doc=doc,
            methods=methods,
            fields=fields or None,
            bases=base_types if base_types else None,
            namespace=current_namespace,
            kind=kind,
            attributes=attributes or None,
            access=access,
            is_abstract=is_abstract,
            is_static=is_static,
            is_sealed=is_sealed,
            is_partial=is_partial,
            generics=generics or None,
        )

    # pylint: disable=too-many-locals
    def extract_function_info(self, node, siblings, idx):
        """
        Extract function information from a method declaration node.
        This includes the method name, return type, parameters, and doc comments.
        """
        method_name = None
        method_doc = self.get_preceding_comment(siblings, idx)
        return_type = None
        access = None
        is_static = False
        is_abstract = False
        is_async = False
        is_virtual = False
        is_override = False
        attributes_m = self.get_attributes(node)
        parameters = []
        for child in node.children:
            if child.type == "identifier":
                method_name = self.get_text(child)
            if child.type == "type":
                return_type = self.get_text(child)
            if child.type == "modifier":
                mod = self.get_text(child)
                if mod == "static":
                    is_static = True
                if mod == "abstract":
                    is_abstract = True
                if mod == "async":
                    is_async = True
                if mod == "virtual":
                    is_virtual = True
                if mod == "override":
                    is_override = True
                if mod in ("public", "private", "protected", "internal"):
                    access = mod
            if child.type == "parameter_list":
                parameters = self.get_parameters(child)
        return FunctionInfo(
            name=method_name or "",
            signature=method_name or "",
            doc=method_doc,
            metrics=None,
            access=access,
            return_type=return_type,
            parameters=parameters,
            attributes=attributes_m or None,
            is_static=is_static,
            is_abstract=is_abstract,
            is_async=is_async,
            is_virtual=is_virtual,
            is_override=is_override,
        )

    def get_text(self, node) -> str:
        """
        Get the text of a node.
        For example, to get the text of a class name.
        
        Args:
            node: The AST node
            
        Returns:
            The text content of the node
        """
        return self._get_text(node)

    def get_preceding_comment(self, siblings, idx) -> Documentation:
        """
        Get the preceding comment for a node.
        
        Args:
            siblings: List of sibling nodes
            idx: Index of the current node in its siblings list
            
        Returns:
            Documentation object or None if no comment is found
        """
        summary = self._get_preceding_comment(siblings, idx)
        if summary:
            return Documentation(summary=summary)
        return None

    def _walk_with_context(self, node, siblings=None, idx=0, current_namespace=None):
        """Walk the AST with context, yielding nodes and their context."""
        # Override to propagate namespace context for C#
        if siblings is None:
            siblings = []
        if node.type == "namespace_declaration":
            ns_name = None
            for child in node.children:
                if child.type == "identifier":
                    ns_name = self.get_text(child)
            for c_idx, child in enumerate(node.children):
                yield from self._walk_with_context(child, node.children, c_idx, ns_name)
            return
        yield (node, siblings, idx, current_namespace)
        for c_idx, child in enumerate(node.children):
            yield from self._walk_with_context(
                child, node.children, c_idx, current_namespace
            )

    def is_class_child(self, node) -> bool:
        """
        Check if a node is a child of a class/struct/interface/enum.
        
        Args:
            node: The AST node to check
            
        Returns:
            True if the node is a child of a class/struct/interface/enum, False otherwise
        """
        # Returns True if node is a child of a class/struct/interface/enum
        parent = getattr(node, "parent", None)
        while parent:
            if parent.type in (
                "class_declaration",
                "struct_declaration",
                "interface_declaration",
                "enum_declaration",
            ):
                return True
            parent = getattr(parent, "parent", None)
        return False

    def get_language(self) -> str:
        """Return the language this analyzer is for."""
        return "csharp"

    def get_modifiers(self, node) -> list:
        """
        Get the modifiers for a node.
        
        Args:
            node: The AST node
            
        Returns:
            List of modifier strings
        """
        mods = []
        for child in node.children:
            if child.type == "modifier":
                mods.append(self.get_text(child))
        return mods

    def get_attributes(self, node) -> list:
        """
        Get the attributes for a node.
        
        Args:
            node: The AST node
            
        Returns:
            List of attribute strings
        """
        attrs = []
        for child in node.children:
            if child.type == "attribute_list":
                for attr in child.children:
                    if attr.type == "attribute":
                        attrs.append(self.get_text(attr))
        return attrs

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a method declaration node.
        
        Args:
            node: The AST node representing a parameter list
            
        Returns:
            List of MethodParameter objects
        """
        params = []
        for child in node.children:
            if child.type == "parameter":
                pname = None
                ptype = None
                for pchild in child.children:
                    if pchild.type == "identifier":
                        pname = self.get_text(pchild)
                    if pchild.type == "type":
                        ptype = self.get_text(pchild)
                params.append(MethodParameter(name=pname or "", type=ptype))
        return params
