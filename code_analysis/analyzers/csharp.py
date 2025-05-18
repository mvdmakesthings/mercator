"""
Analyzer for C# source files.
"""

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.models import FileAnalysisResult, ClassInfo, FunctionInfo, Documentation, Dependency, MethodParameter, FieldInfo
from code_analysis.ast_parser import ASTParser
from code_analysis.metrics import calculate_metrics
from code_analysis.detectors.code_smells import detect_code_smells
from code_analysis.extractors.dependency_csharp import CSharpDependencyExtractor

class CSharpAnalyzer(BaseAnalyzer):
    """
    Analyzer for C# source files.
    Extracts namespaces, classes, methods, and doc comments using Tree-sitter.
    """
    def analyze(self) -> FileAnalysisResult:
        parser = ASTParser("csharp")
        tree = parser.parse(self.code)
        root = tree
        classes = []
        functions = []
        dependencies = set()
        namespaces = []
        # Helper to find preceding comment sibling
        def get_preceding_comment(siblings, idx):
            if idx > 0 and siblings[idx-1].type == "comment":
                return Documentation(summary=self.code[siblings[idx-1].start_byte:siblings[idx-1].end_byte].strip())
            return None
        def get_text(node):
            return self.code[node.start_byte:node.end_byte]
        def get_modifiers(node):
            # Collects access and other modifiers
            mods = []
            for child in node.children:
                if child.type == "modifier":
                    mods.append(get_text(child))
            return mods
        def get_attributes(node):
            attrs = []
            for child in node.children:
                if child.type == "attribute_list":
                    for attr in child.children:
                        if attr.type == "attribute":
                            attrs.append(get_text(attr))
            return attrs
        def get_parameters(node):
            params = []
            for child in node.children:
                if child.type == "parameter":
                    pname = None
                    ptype = None
                    for pchild in child.children:
                        if pchild.type == "identifier":
                            pname = get_text(pchild)
                        if pchild.type == "type":
                            ptype = get_text(pchild)
                    params.append(MethodParameter(name=pname or "", type=ptype))
            return params
        def walk(node, siblings=None, idx=0, parent_kind=None, current_namespace=None):
            if siblings is None:
                siblings = []
            # Namespace
            if node.type == "namespace_declaration":
                ns_name = None
                for child in node.children:
                    if child.type == "identifier":
                        ns_name = get_text(child)
                namespaces.append(ns_name)
                for c_idx, child in enumerate(node.children):
                    walk(child, node.children, c_idx, node.type, ns_name)
                return
            # Using dependencies
            if node.type == "using_directive":
                for child in node.children:
                    if child.type == "identifier":
                        dependencies.add(get_text(child))
            # Class/struct/interface/enum
            if node.type in ("class_declaration", "struct_declaration", "interface_declaration", "enum_declaration"):
                class_name = None
                doc = get_preceding_comment(siblings, idx)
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
                attributes = get_attributes(node)
                for child in node.children:
                    if child.type == "identifier":
                        class_name = get_text(child)
                    if child.type == "base_list":
                        for base in child.children:
                            if base.type == "identifier":
                                base_types.append(get_text(base))
                    if child.type == "type_parameter_list":
                        for g in child.children:
                            if g.type == "type_parameter":
                                generics.append(get_text(g))
                    if child.type == "declaration_list":
                        for m_idx, member in enumerate(child.children):
                            # Fields/properties
                            if member.type in ("field_declaration", "property_declaration"):
                                field_name = None
                                field_type = None
                                field_doc = get_preceding_comment(child.children, m_idx)
                                field_access = None
                                is_property = member.type == "property_declaration"
                                is_static = False
                                is_const = False
                                attributes_f = get_attributes(member)
                                for fchild in member.children:
                                    if fchild.type == "identifier":
                                        field_name = get_text(fchild)
                                    if fchild.type == "type":
                                        field_type = get_text(fchild)
                                    if fchild.type == "modifier":
                                        if get_text(fchild) == "static":
                                            is_static = True
                                        if get_text(fchild) == "const":
                                            is_const = True
                                        if get_text(fchild) in ("public", "private", "protected", "internal"):
                                            field_access = get_text(fchild)
                                fields.append(FieldInfo(
                                    name=field_name or "",
                                    type=field_type,
                                    doc=field_doc,
                                    access=field_access,
                                    is_property=is_property,
                                    is_static=is_static,
                                    is_const=is_const,
                                    attributes=attributes_f or None
                                ))
                            # Methods
                            if member.type == "method_declaration":
                                method_name = None
                                method_doc = get_preceding_comment(child.children, m_idx)
                                return_type = None
                                access = None
                                is_static = False
                                is_abstract = False
                                is_async = False
                                is_virtual = False
                                is_override = False
                                attributes_m = get_attributes(member)
                                parameters = []
                                for mchild in member.children:
                                    if mchild.type == "identifier":
                                        method_name = get_text(mchild)
                                    if mchild.type == "type":
                                        return_type = get_text(mchild)
                                    if mchild.type == "modifier":
                                        mod = get_text(mchild)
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
                                    if mchild.type == "parameter_list":
                                        parameters = get_parameters(mchild)
                                methods.append(FunctionInfo(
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
                                    is_override=is_override
                                ))
                # Class-level modifiers
                for child in node.children:
                    if child.type == "modifier":
                        mod = get_text(child)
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
                classes.append(ClassInfo(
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
                    generics=generics or None
                ))
            elif node.type == "method_declaration":
                # Top-level method (outside class)
                method_name = None
                method_doc = get_preceding_comment(siblings, idx)
                return_type = None
                access = None
                is_static = False
                is_abstract = False
                is_async = False
                is_virtual = False
                is_override = False
                attributes_m = get_attributes(node)
                parameters = []
                for child in node.children:
                    if child.type == "identifier":
                        method_name = get_text(child)
                    if child.type == "type":
                        return_type = get_text(child)
                    if child.type == "modifier":
                        mod = get_text(child)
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
                        parameters = get_parameters(child)
                functions.append(FunctionInfo(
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
                    is_override=is_override
                ))
            for c_idx, child in enumerate(node.children):
                walk(child, node.children, c_idx, node.type, current_namespace)
        walk(root)
        # Use the dependency extractor for more robust extraction
        dep_objs = CSharpDependencyExtractor(self.code).extract()
        # Calculate metrics and code smells for the file
        file_metrics = calculate_metrics(self.code)
        file_code_smells = detect_code_smells(self.code)
        # Optionally, calculate metrics and code smells for each function/method
        for cls in classes:
            for method in cls.methods:
                method.metrics = calculate_metrics(method.signature)
                # Optionally, add code smells per method (not just file)
        for func in functions:
            func.metrics = calculate_metrics(func.signature)
        return FileAnalysisResult(
            filepath=self.filepath,
            language="csharp",
            classes=classes,
            functions=functions,
            dependencies=dep_objs,
            metrics=file_metrics,
            code_smells=file_code_smells,
            errors=[]
        )

    def get_language(self):
        """Return the language this analyzer is for."""
        return "csharp"
