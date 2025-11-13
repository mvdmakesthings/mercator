"""
Analyzer for Ruby source files.
"""

from typing import List, Any, Optional

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.utils import ClassExtractionConfig, ClassInfoBuilder
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
)

# Ruby class extraction configuration
RUBY_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"constant", "constant_path"},
    base_node_types=set(),  # Ruby doesn't use same structure for bases
    body_node_types=set(),  # Ruby class body is different
    method_node_types={"method", "singleton_method"},  # Include both instance and class methods
    field_node_types={"instance_variable"}
)


class RubyClassInfoBuilder(ClassInfoBuilder):
    """Ruby-specific class info builder."""

    def extract(self, node, siblings, idx, post_process_method=None):
        """
        Ruby has a simpler structure - methods and fields are direct children.

        Override to handle Ruby's flat structure without a body node.
        """
        from code_analysis.models import ClassInfo, Documentation

        if not self.config:
            raise ValueError("Configuration must be set via with_config() before extraction")

        children = self.analyzer.get_node_children(node)

        # Extract class components using helper methods
        class_name = self._extract_class_name(children)
        if not class_name:
            return None

        bases = self._extract_bases(children)
        doc_text = self.analyzer.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        methods, fields = self._extract_members(children)

        # Track included/extended modules
        included_modules = self._extract_included_modules(children)

        return ClassInfo(
            name=class_name,
            methods=methods,
            fields=fields,
            bases=bases if bases else None,
            doc=doc,
            # Store modules in namespace field (Ruby modules act like mixins)
            namespace=", ".join(included_modules) if included_modules else None,
        )

    def _extract_class_name(self, children):
        """Extract class name from constant or constant_path node."""
        for child in children:
            child_type = self.analyzer.get_node_type(child)
            if child_type in {"constant", "constant_path"}:
                return self.analyzer.get_text(child)
        return ""

    def _extract_bases(self, children):
        """Extract base classes from superclass node."""
        bases = []
        for child in children:
            if self.analyzer.get_node_type(child) == "superclass":
                superclass_children = self.analyzer.get_node_children(child)
                for sc_child in superclass_children:
                    sc_child_type = self.analyzer.get_node_type(sc_child)
                    if sc_child_type in {"constant", "scope_resolution"}:
                        bases.append(self.analyzer.get_text(sc_child))
                        break
        return bases

    def _extract_members(self, children):
        """Extract methods and fields from body_statement or direct children."""
        methods: List[FunctionInfo] = []
        fields: List[FieldInfo] = []
        current_access = "public"  # Ruby defaults to public

        for m_idx, child in enumerate(children):
            child_type = self.analyzer.get_node_type(child)

            # Methods/fields inside body_statement
            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                for b_idx, body_child in enumerate(body_children):
                    current_access = self._process_member(
                        body_child, body_children, b_idx, methods, fields, current_access
                    )

            # Direct child methods/fields/singleton_class
            elif child_type in {"method", "singleton_method", "instance_variable", "singleton_class"}:
                current_access = self._process_member(child, children, m_idx, methods, fields, current_access)

        return methods, fields

    def _process_member(self, node, siblings, idx, methods, fields, current_access="public"):
        """
        Process a single member node (method or field).

        Returns the updated access modifier level.
        """
        node_type = self.analyzer.get_node_type(node)

        # Check for access modifier changes
        if node_type == "identifier":
            identifier_text = self.analyzer.get_text(node)
            if identifier_text in {"public", "private", "protected"}:
                return identifier_text

        # Check for attr_accessor/attr_reader/attr_writer
        if node_type == "call":
            attr_fields = self._extract_attr_accessors(node, current_access)
            fields.extend(attr_fields)
            return current_access

        # Handle singleton classes (class << self)
        if node_type == "singleton_class":
            singleton_methods, _ = self._extract_singleton_class_members(node)
            methods.extend(singleton_methods)
            return current_access

        # Process methods
        if node_type in {"method", "singleton_method"}:
            method = self.analyzer.extract_function_info(node, siblings, idx)
            # Set access modifier on method
            method.access = current_access
            methods.append(method)
        elif node_type == "instance_variable":
            field = self._extract_field(node, siblings, idx, current_access)
            if field:
                fields.append(field)

        return current_access

    def _extract_field(self, field_node, siblings, idx, access="public"):
        """Extract instance variable field."""
        name = self.analyzer.get_text(field_node)
        doc_text = self.analyzer.get_doc_comment(field_node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        return FieldInfo(
            name=name,
            type=None,  # Ruby is dynamically typed
            doc=doc,
            access=access,
        )

    def _extract_attr_accessors(self, call_node, access="public"):
        """
        Extract attr_accessor, attr_reader, attr_writer as synthetic fields.

        Returns a list of FieldInfo objects representing the generated accessors.
        """
        fields: List[FieldInfo] = []
        children = self.analyzer.get_node_children(call_node)

        # Get the method name (attr_accessor, attr_reader, attr_writer)
        method_name = None
        for child in children:
            if self.analyzer.get_node_type(child) == "identifier":
                method_name = self.analyzer.get_text(child)
                break

        if method_name not in {"attr_accessor", "attr_reader", "attr_writer"}:
            return fields

        # All attr_* declarations create properties
        is_property = True
        is_writable = method_name in {"attr_accessor", "attr_writer"}

        # Extract attribute names from argument_list
        for child in children:
            if self.analyzer.get_node_type(child) == "argument_list":
                arg_children = self.analyzer.get_node_children(child)
                for arg in arg_children:
                    arg_type = self.analyzer.get_node_type(arg)
                    if arg_type in {"simple_symbol", "delimited_symbol"}:
                        # Extract symbol name (remove : prefix)
                        attr_name = self.analyzer.get_text(arg)
                        if attr_name.startswith(":"):
                            attr_name = attr_name[1:]

                        # Create field info
                        fields.append(FieldInfo(
                            name=f"@{attr_name}",
                            type=None,  # Ruby is dynamically typed
                            doc=None,
                            access=access,
                            is_property=is_property,
                            attributes=[method_name] if is_writable else None,
                        ))

        return fields

    def _extract_included_modules(self, children):
        """Extract modules that are included or extended."""
        modules = []
        for child in children:
            child_type = self.analyzer.get_node_type(child)

            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                modules.extend(self._extract_included_modules(body_children))
            elif child_type == "call":
                # Check if it's an include or extend call
                call_children = self.analyzer.get_node_children(child)
                method_name = None
                module_name = None

                for call_child in call_children:
                    call_child_type = self.analyzer.get_node_type(call_child)
                    if call_child_type == "identifier":
                        method_name = self.analyzer.get_text(call_child)
                    elif call_child_type == "argument_list":
                        # Get first argument (module name)
                        arg_children = self.analyzer.get_node_children(call_child)
                        for arg in arg_children:
                            arg_type = self.analyzer.get_node_type(arg)
                            if arg_type in {"constant", "scope_resolution"}:
                                module_name = self.analyzer.get_text(arg)
                                break

                if method_name in {"include", "extend"} and module_name:
                    modules.append(f"{method_name} {module_name}")

        return modules

    def _extract_singleton_class_members(self, singleton_node):
        """Extract methods from singleton class (class << self) blocks."""
        methods = []
        fields: List[FieldInfo] = []
        current_access = "public"

        children = self.analyzer.get_node_children(singleton_node)
        for child in children:
            child_type = self.analyzer.get_node_type(child)

            # Skip self or object reference
            if child_type in {"self", "constant"}:
                continue

            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                for b_idx, body_child in enumerate(body_children):
                    body_child_type = self.analyzer.get_node_type(body_child)

                    # Check for access modifiers
                    if body_child_type == "identifier":
                        identifier_text = self.analyzer.get_text(body_child)
                        if identifier_text in {"public", "private", "protected"}:
                            current_access = identifier_text
                            continue

                    # Extract methods from singleton class
                    if body_child_type == "method":
                        method = self.analyzer.extract_function_info(body_child, body_children, b_idx)
                        # Mark as static and set access
                        method.is_static = True
                        method.access = current_access
                        methods.append(method)
            # Handle direct method children (not in body_statement)
            elif child_type == "method":
                method = self.analyzer.extract_function_info(child, children, len(methods))
                method.is_static = True
                method.access = current_access
                methods.append(method)

        return methods, fields


class RubyAnalyzer(BaseAnalyzer):
    """
    Analyzer for Ruby source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def get_language(self) -> str:
        return "ruby"

    def extract_classes(self, root) -> List[ClassInfo]:
        """
        Extract class and module information from class/module definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        Modules are treated as classes with kind="module".
        """
        classes = []
        for node, siblings, idx, parent in self.walk_ast(root):
            node_type = self.get_node_type(node)
            if node_type == "class":
                class_info = self.extract_class_info(node, siblings, idx)
                # Filter out None values (e.g., "class" keyword tokens)
                if class_info is not None:
                    classes.append(class_info)
            elif node_type == "module":
                module_info = self.extract_module_info(node, siblings, idx)
                if module_info is not None:
                    classes.append(module_info)
        return classes

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method definition nodes.
        This includes both instance methods and class methods (singleton_method).
        """
        functions = []
        for node, siblings, idx, parent in self.walk_ast(root):
            node_type = self.get_node_type(node)
            if node_type in {"method", "singleton_method"} and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_class_info(self, node: Any, siblings: List[Any], idx: int) -> Optional[ClassInfo]:
        """
        Extract class information from a class definition node.

        Uses RubyClassInfoBuilder for consistent extraction pattern.
        """
        builder = RubyClassInfoBuilder(self).with_config(RUBY_CLASS_CONFIG)
        class_info: Optional[ClassInfo] = builder.extract(node, siblings, idx)
        if class_info:
            class_info.kind = "class"
        return class_info

    def extract_module_info(self, node: Any, siblings: List[Any], idx: int) -> Optional[ClassInfo]:
        """
        Extract module information from a module definition node.

        Modules in Ruby are similar to mixins/interfaces. We treat them as
        classes with kind="module" for consistency.
        """
        builder = RubyClassInfoBuilder(self).with_config(RUBY_CLASS_CONFIG)
        module_info: Optional[ClassInfo] = builder.extract(node, siblings, idx)
        if module_info:
            module_info.kind = "module"
        return module_info

    def extract_function_info(self, node: Any, siblings: List[Any], idx: int) -> FunctionInfo:
        """
        Extract function information from a method definition node.

        Uses BaseAnalyzer helper methods for consistency.
        Marks singleton_method nodes (class methods) as static.
        """
        func_name = ""
        parameters = []

        # Check if this is a class method (singleton_method node)
        node_type = self.get_node_type(node)
        is_static = (node_type == "singleton_method")

        # Get method name
        children = self.get_node_children(node)
        for child in children:
            child_type = self.get_node_type(child)
            # For singleton_method, skip the 'self' or class name prefix
            # and get the actual method identifier
            if child_type == "identifier":
                func_name = self.get_text(child)
                break
            # For singleton methods like "def self.method_name", there might be
            # other node types before the identifier
            elif child_type in {"self", "constant"}:
                continue

        # Get parameters from parameters list
        for child in children:
            if self.get_node_type(child) == "method_parameters":
                param_children = self.get_node_children(child)
                for param in param_children:
                    if self.get_node_type(param) == "identifier":
                        parameters.append(MethodParameter(
                            name=self.get_text(param),
                            type=None,  # Ruby is dynamically typed
                        ))

        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        return FunctionInfo(
            name=func_name,
            parameters=parameters,
            doc=doc,
            signature=self.get_text(node),
            metrics={},  # Metrics will be calculated later in analyze()
            is_static=is_static,
        )

    def get_doc_comment(self, node: Any) -> str:
        """
        Get documentation comment for a node.

        Supports:
        - Single-line comments (# comment)
        - Multi-line comments (=begin...=end blocks)
        - RDoc style comments with @param, @return, etc.
        """
        comments: List[str] = []

        # Look for prev_sibling comments (typical case)
        current = node.prev_sibling
        while current:
            if current.type == "comment":
                comment_text = self._extract_comment_text(current)
                if comment_text:
                    comments.insert(0, comment_text)
                current = current.prev_sibling
            else:
                # Stop when we hit a non-comment node
                break

        # If no prev_sibling comments, check parent's prev_sibling (for class-level docs)
        if not comments and node.parent:
            current = node.parent.prev_sibling
            while current:
                if current.type == "comment":
                    comment_text = self._extract_comment_text(current)
                    if comment_text:
                        comments.insert(0, comment_text)
                    current = current.prev_sibling
                else:
                    break

        return '\n'.join(comments) if comments else ""

    def _extract_comment_text(self, comment_node: Any) -> str:
        """Extract text from a comment node, handling both # and =begin...=end styles."""
        content: str = comment_node.text.decode('utf-8')

        # Handle =begin...=end multi-line comments
        if content.strip().startswith("=begin"):
            lines = content.split('\n')
            doc_lines = []
            in_doc = False
            for line in lines:
                if line.strip().startswith("=begin"):
                    in_doc = True
                    continue
                elif line.strip().startswith("=end"):
                    break
                elif in_doc:
                    doc_lines.append(line.strip())
            return '\n'.join(doc_lines) if doc_lines else ""
        else:
            # Regular # comment
            content = content.strip()
            # Remove leading # and space
            if content.startswith('#'):
                content = content[1:].strip()
            return content

    def get_class_node_types(self) -> list:
        """Return Ruby class and module node types."""
        return ["class", "module"]