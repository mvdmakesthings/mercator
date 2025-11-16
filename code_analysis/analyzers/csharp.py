"""
Analyzer for C# source files.

This module provides functionality to analyze C# source code files.
It extracts information about classes, methods, namespaces, and dependencies.
"""

import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional
from xml.etree.ElementTree import ParseError

from code_analysis.analyzers.base import BaseAnalyzer, AnalyzerConfig
from code_analysis.extractors.dependency_csharp import CSharpDependencyExtractor
from code_analysis.models import (
    AnyDocumentation,
    ClassInfo,
    Documentation,
    ExceptionDoc,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)

# C# parameter extraction configuration
CSHARP_PARAM_CONFIG = {
    "param_list_types": ["parameter_list"],
    "param_node_types": ["parameter"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type"],
    "default_node_types": ["equals_value_clause"],
}


class CSharpAnalyzer(BaseAnalyzer):
    """
    Analyzer for C# source files.

    This analyzer uses Tree-sitter to parse C# source code and extract:
    - Namespaces and using directives
    - Classes, structs, interfaces, and enums
    - Methods and properties
    - Documentation comments
    - Dependencies
    """

    def __init__(self, filepath: str, code: str, config: Optional[AnalyzerConfig] = None):
        """Initialize the C# analyzer."""
        super().__init__(filepath, code, config)
        self.current_namespace = None

    def get_language(self) -> str:
        """Return the language identifier."""
        return "csharp"

    def get_class_node_types(self) -> List[str]:
        """Return the AST node types that represent classes in C#."""
        return ["class_declaration", "struct_declaration", "interface_declaration", "enum_declaration"]

    def extract_dependencies(self) -> List[str]:
        """Extract dependencies from using directives."""
        dep_objs = CSharpDependencyExtractor(self.code).extract()
        return [str(dep.name) for dep in dep_objs]

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class information from class declaration nodes.

        This method walks the AST and extracts information about:
        - Classes, structs, interfaces, and enums
        - Their methods and fields
        - Documentation comments
        - Base types and generic parameters
        - Access modifiers and other attributes

        Args:
            root: Root node of the AST

        Returns:
            List of ClassInfo objects
        """
        classes = []

        def walk(node, current_namespace=None, siblings=None, idx=0):
            node_type = self.get_node_type(node)

            # Track namespace
            if node_type == "namespace_declaration":
                # Store previous namespace in case of nested namespaces
                prev_namespace = current_namespace
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "identifier":
                        current_namespace = self.get_text(child)
                        break

                # Process children in this namespace
                for idx, child in enumerate(self.get_node_children(node)):
                    walk(child, current_namespace, node.children, idx)

                # Restore previous namespace
                current_namespace = prev_namespace
                return

            # Extract class info when we find a class declaration
            if node_type in (
                "class_declaration",
                "struct_declaration",
                "interface_declaration",
                "enum_declaration",
            ):
                classes.append(self._extract_class_info(node, siblings or [], idx, current_namespace))

            # Continue walking the tree
            for idx, child in enumerate(self.get_node_children(node)):
                walk(child, current_namespace, node.children, idx)

        walk(root, None)
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method declaration nodes.

        This method finds top-level functions (not part of any class) and extracts:
        - Function name and signature
        - Return type and parameters
        - Documentation comments
        - Access modifiers and other attributes

        Args:
            root: Root node of the AST

        Returns:
            List of FunctionInfo objects
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if (self.get_node_type(node) == "method_declaration" and
                not self.is_class_child(node)):
                functions.append(self._extract_function_info(node, siblings, idx))
        return functions

    def _extract_class_info(self, node, siblings, idx, namespace) -> ClassInfo:
        """
        Extract detailed information about a class/struct/interface/enum.

        Args:
            node: AST node for the class declaration
            siblings: List of sibling nodes
            idx: Index in siblings list
            namespace: Current namespace

        Returns:
            ClassInfo object with class details
        """
        class_name = None
        doc = self.get_documentation(node, siblings, idx)
        methods = []
        fields = []
        base_types = []
        generics = []
        kind = self.get_node_type(node).replace("_declaration", "")
        access = None
        is_abstract = False
        is_static = False
        is_sealed = False
        is_partial = False
        attributes = self._get_attributes(node)

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            if child_type == "identifier":
                class_name = self.get_text(child)
            elif child_type == "base_list":
                for base in self.get_node_children(child):
                    if self.get_node_type(base) == "identifier":
                        base_types.append(self.get_text(base))
            elif child_type == "type_parameter_list":
                for param in self.get_node_children(child):
                    if self.get_node_type(param) == "type_parameter":
                        generics.append(self.get_text(param))
            elif child_type == "declaration_list":
                for m_idx, member in enumerate(self.get_node_children(child)):
                    member_type = self.get_node_type(member)
                    if member_type in ("field_declaration", "property_declaration"):
                        fields.append(self._extract_field_info(member, child.children, m_idx))
                    elif member_type == "method_declaration":
                        methods.append(self._extract_function_info(member, child.children, m_idx))

        # Process class-level modifiers
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "modifier":
                mod = self.get_text(child)
                if mod == "abstract":
                    is_abstract = True
                elif mod == "static":
                    is_static = True
                elif mod == "sealed":
                    is_sealed = True
                elif mod == "partial":
                    is_partial = True
                elif mod in ("public", "private", "protected", "internal"):
                    access = mod

        return ClassInfo(
            name=class_name or "",
            doc=doc,
            methods=methods,
            fields=fields or None,
            bases=base_types if base_types else None,
            namespace=namespace,
            kind=kind,
            attributes=attributes or None,
            access=access,
            is_abstract=is_abstract,
            is_static=is_static,
            is_sealed=is_sealed,
            is_partial=is_partial,
            generics=generics or None,
        )

    def _extract_function_info(self, node, siblings, idx) -> FunctionInfo:
        """
        Extract detailed information about a method/function.

        Args:
            node: AST node for the method declaration
            siblings: List of sibling nodes
            idx: Index in siblings list

        Returns:
            FunctionInfo object with method details
        """
        method_name = None
        method_doc = self.get_documentation(node, siblings, idx)
        return_type = None
        access = None
        is_static = False
        is_abstract = False
        is_async = False
        is_virtual = False
        is_override = False
        attributes = self._get_attributes(node)
        parameters = []

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            if child_type == "identifier":
                method_name = self.get_text(child)
            elif child_type == "type":
                return_type = self.get_text(child)
            elif child_type == "modifier":
                mod = self.get_text(child)
                if mod == "static":
                    is_static = True
                elif mod == "abstract":
                    is_abstract = True
                elif mod == "async":
                    is_async = True
                elif mod == "virtual":
                    is_virtual = True
                elif mod == "override":
                    is_override = True
                elif mod in ("public", "private", "protected", "internal"):
                    access = mod
            elif child_type == "parameter_list":
                parameters = self._get_parameters(child)

        # Build proper C# method signature
        signature_parts = []
        if access:
            signature_parts.append(access)
        if is_static:
            signature_parts.append("static")
        if is_abstract:
            signature_parts.append("abstract")
        if is_virtual:
            signature_parts.append("virtual")
        if is_override:
            signature_parts.append("override")
        if is_async:
            signature_parts.append("async")
        if return_type:
            signature_parts.append(return_type)

        # Build parameter list
        param_list = ", ".join(p.name for p in parameters if p.name) if parameters else ""
        method_signature = f"{' '.join(signature_parts)} {method_name}({param_list})"

        return FunctionInfo(
            name=method_name or "",
            signature=method_signature,
            doc=method_doc,
            metrics=None,  # Metrics are calculated later
            access=access,
            return_type=return_type,
            parameters=parameters,
            attributes=attributes or None,
            is_static=is_static,
            is_abstract=is_abstract,
            is_async=is_async,
            is_virtual=is_virtual,
            is_override=is_override,
        )

    def _extract_field_info(self, node, siblings, idx) -> FieldInfo:
        """
        Extract information about a field or property.

        Args:
            node: AST node for the field/property declaration
            siblings: List of sibling nodes
            idx: Index in siblings list

        Returns:
            FieldInfo object with field details
        """
        field_name = None
        field_type = None
        field_doc = self.get_documentation(node, siblings, idx)
        field_access = None
        is_property = self.get_node_type(node) == "property_declaration"
        is_static = False
        is_const = False
        attributes = self._get_attributes(node)

        for child in self.get_node_children(node):
            child_type = self.get_node_type(child)

            if child_type == "identifier":
                field_name = self.get_text(child)
            elif child_type == "type":
                field_type = self.get_text(child)
            elif child_type == "modifier":
                mod = self.get_text(child)
                if mod == "static":
                    is_static = True
                elif mod == "const":
                    is_const = True
                elif mod in ("public", "private", "protected", "internal"):
                    field_access = mod

        return FieldInfo(
            name=field_name or "",
            type=field_type,
            doc=field_doc,
            access=field_access,
            is_property=is_property,
            is_static=is_static,
            is_const=is_const,
            attributes=attributes or None,
        )

    def _get_attributes(self, node) -> List[str]:
        """
        Extract attributes from a node.

        Args:
            node: AST node

        Returns:
            List of attribute strings
        """
        attrs = []
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "attribute_list":
                for attr in self.get_node_children(child):
                    if self.get_node_type(attr) == "attribute":
                        attrs.append(self.get_text(attr))
        return attrs

    def _get_parameters(self, node) -> List[MethodParameter]:
        """
        Extract parameters from a parameter list node.

        Uses the generic parameter extraction with C#-specific configuration.

        Args:
            node: AST node for parameter list

        Returns:
            List of MethodParameter objects
        """
        return self._extract_parameters_generic(node, CSHARP_PARAM_CONFIG)

    def get_documentation(self, node, siblings: List, idx: int) -> Optional[AnyDocumentation]:
        """
        Extract XML documentation comments for C# code elements.

        C# uses XML documentation comments starting with /// for documenting
        code elements. This method collects all preceding /// comments,
        parses the XML structure, and extracts structured documentation.

        Args:
            node: AST node for the code element
            siblings: List of sibling nodes
            idx: Index of the node in siblings list

        Returns:
            StructuredDocumentation if XML doc comments found, Documentation for
            simple comments, or None if no documentation
        """
        if not self.config.extract_documentation:
            return None

        # Collect all preceding comment lines that start with ///
        doc_comments: List[str] = []
        i = idx - 1
        while i >= 0:
            sibling = siblings[i]
            if self.get_node_type(sibling) == "comment":
                comment_text = self.get_text(sibling).strip()
                if comment_text.startswith("///"):
                    doc_comments.insert(0, comment_text)
                    i -= 1
                elif comment_text.startswith("//"):
                    # Regular comment, not XML doc, stop here
                    break
                else:
                    i -= 1
            else:
                # Non-comment node, stop looking
                break

        if not doc_comments:
            return None

        # Join all XML doc comments and parse
        xml_text = "\n".join(doc_comments)
        return self._parse_xml_doc_comment(xml_text)

    def _parse_xml_doc_comment(self, comment_text: str) -> Optional[AnyDocumentation]:
        """
        Parse C# XML documentation comment and extract structured information.

        Supports XML tags including:
        - <summary>: Short description
        - <remarks>: Detailed description
        - <param name="x">: Parameter documentation
        - <returns>: Return value documentation
        - <exception cref="Type">: Exception documentation
        - <example>: Code examples
        - <seealso cref="..."/>: Related references

        Args:
            comment_text: Raw comment text with /// prefixes

        Returns:
            StructuredDocumentation if XML tags found, Documentation for simple
            text, or None if parsing fails
        """
        try:
            # Remove /// prefixes and clean up
            lines = []
            for line in comment_text.split("\n"):
                line = line.strip()
                if line.startswith("///"):
                    line = line[3:].strip()
                lines.append(line)

            xml_content = "\n".join(lines)

            # Try to wrap in a root element for parsing
            wrapped_xml = f"<doc>{xml_content}</doc>"

            try:
                root = ET.fromstring(wrapped_xml)
            except ParseError:
                # If XML parsing fails, treat as simple documentation
                # Extract just the text content
                text = re.sub(r"<[^>]+>", "", xml_content).strip()
                if text:
                    return Documentation(summary=text)
                return None

            # Extract structured documentation
            summary = None
            details = None
            parameters: Dict[str, ParameterDoc] = {}
            returns = None
            exceptions = []
            examples = []
            see_also = []

            # Extract <summary> tag
            summary_elem = root.find("summary")
            if summary_elem is not None:
                summary = self._extract_xml_text(summary_elem)

            # Extract <remarks> tag for details
            remarks_elem = root.find("remarks")
            if remarks_elem is not None:
                details = self._extract_xml_text(remarks_elem)

            # Extract <param> tags
            for param_elem in root.findall("param"):
                param_name = param_elem.get("name")
                if param_name:
                    param_desc = self._extract_xml_text(param_elem)
                    parameters[param_name] = ParameterDoc(
                        name=param_name,
                        description=param_desc
                    )

            # Extract <returns> tag
            returns_elem = root.find("returns")
            if returns_elem is not None:
                return_desc = self._extract_xml_text(returns_elem)
                returns = ReturnDoc(description=return_desc)

            # Extract <exception> tags
            for exception_elem in root.findall("exception"):
                exception_type = exception_elem.get("cref", "Exception")
                exception_desc = self._extract_xml_text(exception_elem)
                exceptions.append(ExceptionDoc(
                    type=exception_type,
                    description=exception_desc
                ))

            # Extract <example> tags
            for example_elem in root.findall("example"):
                example_text = self._extract_xml_text(example_elem)
                examples.append(example_text)

            # Extract <seealso> tags
            for seealso_elem in root.findall("seealso"):
                cref = seealso_elem.get("cref")
                if cref:
                    see_also.append(cref)

            # Extract <typeparam> as additional notes (for generic types)
            typeparam_notes = []
            for typeparam_elem in root.findall("typeparam"):
                param_name = typeparam_elem.get("name")
                param_desc = self._extract_xml_text(typeparam_elem)
                if param_name and param_desc:
                    typeparam_notes.append(f"Type parameter {param_name}: {param_desc}")

            notes = "\n".join(typeparam_notes) if typeparam_notes else None

            # If we have any structured content, return StructuredDocumentation
            if parameters or returns or exceptions or examples or see_also or notes:
                return StructuredDocumentation(
                    summary=summary or "",
                    details=details,
                    parameters=parameters,
                    returns=returns,
                    exceptions=exceptions,
                    examples=examples,
                    see_also=see_also,
                    notes=notes
                )
            # Otherwise, return simple Documentation
            elif summary:
                return Documentation(summary=summary, details=details)

            return None

        except Exception:  # pylint: disable=broad-except
            # If anything goes wrong, fail gracefully
            return None

    def _extract_xml_text(self, element: ET.Element) -> str:
        """
        Extract text content from an XML element, including nested elements.

        Handles both direct text and text within nested tags like <para>,
        <c>, <code>, etc.

        Args:
            element: XML element to extract text from

        Returns:
            Cleaned text content with normalized whitespace
        """
        # Get all text content, including from nested elements
        text_parts = []

        # Get text directly in this element
        if element.text:
            text_parts.append(element.text.strip())

        # Get text from child elements
        for child in element:
            child_text = self._extract_xml_text(child)
            if child_text:
                text_parts.append(child_text)
            if child.tail:
                text_parts.append(child.tail.strip())

        # Join and clean up whitespace
        full_text = " ".join(text_parts)
        # Normalize multiple spaces/newlines to single spaces
        full_text = re.sub(r"\s+", " ", full_text).strip()

        return full_text
