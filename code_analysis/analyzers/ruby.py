"""
Analyzer for Ruby source files.
"""
from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional, Tuple

from tree_sitter import Node

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.utils import ClassExtractionConfig, ClassInfoBuilder
from code_analysis.models import (
    ClassInfo,
    ConstantInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
    RefinementInfo,
)
from code_analysis.analyzers.ruby_utils.framework_patterns import (
    RubyFrameworkPatternDetector,
    FrameworkPatternsResult,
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

    def extract(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        post_process_method: Optional[Callable[..., None]] = None
    ) -> Optional[ClassInfo]:
        """
        Extract class information from a Ruby class declaration node.

        Ruby classes have a flat structure where methods and fields are direct children
        rather than nested in a body node. This method handles Ruby-specific features
        including module inclusion, singleton methods, and attr_accessors.

        Args:
            node: The class declaration AST node
            siblings: Sibling nodes for context
            idx: Index of this node among siblings
            post_process_method: Optional callback for processing methods (unused in Ruby)

        Returns:
            ClassInfo object with all class members, or None if class name not found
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
        methods, fields, constants = self._extract_members(children)

        # Track included/extended modules
        included_modules = self._extract_included_modules(children)

        return ClassInfo(
            name=class_name,
            methods=methods,
            fields=fields,
            constants=constants if constants else None,
            bases=bases if bases else None,
            doc=doc,
            # Store modules in namespace field (Ruby modules act like mixins)
            namespace=", ".join(included_modules) if included_modules else None,
        )

    def _extract_class_name(self, children: List[Node]) -> str:
        """
        Extract class name from child nodes.

        Searches for constant or constant_path nodes among children
        and returns the first match as the class name.

        Args:
            children: List of AST child nodes to search

        Returns:
            Class name as string, or empty string if not found
        """
        for child in children:
            child_type = self.analyzer.get_node_type(child)
            if child_type in {"constant", "constant_path"}:
                return self.analyzer.get_text(child)
        return ""

    def _extract_bases(self, children: List[Node]) -> List[str]:
        """
        Extract base class names from superclass node.

        Ruby supports single inheritance. This method finds the superclass
        node and extracts the parent class name.

        Args:
            children: List of AST child nodes to search

        Returns:
            List of base class names (single element for Ruby's single inheritance)
        """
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

    def _extract_members(
        self,
        children: List[Node]
    ) -> Tuple[List[FunctionInfo], List[FieldInfo], List[ConstantInfo]]:
        """
        Extract all class members (methods, fields, constants) from child nodes.

        Processes both body_statement nodes and direct children to extract:
        - Instance and class methods
        - Instance variables and attr_accessors
        - Class constants
        - Singleton class methods (class << self)

        Tracks access modifiers (public, private, protected) as it processes members.

        Args:
            children: List of AST child nodes from the class declaration

        Returns:
            Tuple of (methods, fields, constants) lists
        """
        methods: List[FunctionInfo] = []
        fields: List[FieldInfo] = []
        constants: List[ConstantInfo] = []
        current_access = "public"  # Ruby defaults to public

        for m_idx, child in enumerate(children):
            child_type = self.analyzer.get_node_type(child)

            # Methods/fields/constants inside body_statement
            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                for b_idx, body_child in enumerate(body_children):
                    current_access = self._process_member(
                        body_child, body_children, b_idx, methods, fields, constants, current_access
                    )

            # Direct child methods/fields/constants/singleton_class
            elif child_type in {
                "method",
                "singleton_method",
                "instance_variable",
                "singleton_class",
                "assignment",
            }:
                current_access = self._process_member(
                    child, children, m_idx, methods, fields, constants, current_access
                )

        return methods, fields, constants

    def _process_member(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        methods: List[FunctionInfo],
        fields: List[FieldInfo],
        constants: List[ConstantInfo],
        current_access: str = "public"
    ) -> str:
        """
        Process a single member node and append to appropriate collection.

        Handles different member types:
        - Access modifier declarations (public, private, protected)
        - Method definitions (instance and singleton)
        - Instance variables
        - Constants (assignments to uppercase identifiers)
        - Attr accessors (attr_reader, attr_writer, attr_accessor)
        - Singleton class blocks (class << self)

        Args:
            node: The AST node to process
            siblings: Sibling nodes for context
            idx: Index of this node among siblings
            methods: List to append methods to (modified in-place)
            fields: List to append fields to (modified in-place)
            constants: List to append constants to (modified in-place)
            current_access: Current access modifier level

        Returns:
            Updated access modifier level (may change if node is access modifier)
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

        # Process constants (assignment nodes with constant left side)
        if node_type == "assignment":
            constant = self._extract_constant(node, siblings, idx, current_access)
            if constant:
                constants.append(constant)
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

    def _extract_field(
        self,
        field_node: Node,
        siblings: List[Node],
        idx: int,
        access: str = "public"
    ) -> FieldInfo:
        """
        Extract instance variable field from field node.

        Args:
            field_node: AST node representing an instance variable (@variable)
            siblings: Sibling nodes for documentation extraction
            idx: Index of this node among siblings
            access: Access modifier (public, private, protected)

        Returns:
            FieldInfo object representing the instance variable
        """
        name = self.analyzer.get_text(field_node)
        doc_text = self.analyzer.get_doc_comment(field_node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None
        return FieldInfo(
            name=name,
            type=None,  # Ruby is dynamically typed
            doc=doc,
            access=access,
        )

    def _extract_constant(
        self,
        assignment_node: Node,
        siblings: List[Node],
        idx: int,
        access: str = "public"
    ) -> Optional[ConstantInfo]:
        """
        Extract constant from assignment node.

        Constants in Ruby are identifiers that start with an uppercase letter.

        Returns:
            ConstantInfo if this is a constant assignment, None otherwise
        """
        children = self.analyzer.get_node_children(assignment_node)

        # Find the left side (constant name) and right side (value)
        constant_name = None
        constant_value = None

        for child in children:
            child_type = self.analyzer.get_node_type(child)

            # Left side - must be a constant
            if child_type == "constant":
                constant_name = self.analyzer.get_text(child)
            # Right side - the value being assigned
            elif child_type != "=":  # Skip the = token
                constant_value = self.analyzer.get_text(child)

        # Only extract if we found a constant name (starts with uppercase)
        if constant_name and constant_name[0].isupper():
            doc_text = self.analyzer.get_doc_comment(assignment_node)
            doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

            return ConstantInfo(
                name=constant_name,
                value=constant_value,
                type=None,  # Ruby is dynamically typed
                doc=doc,
                access=access,
            )

        return None

    def _extract_attr_accessors(
        self,
        call_node: Node,
        access: str = "public"
    ) -> List[FieldInfo]:
        """
        Extract Ruby attr_accessor/reader/writer declarations as synthetic fields.

        Ruby's attr_* methods generate getter/setter methods for instance variables.
        This method creates FieldInfo objects to represent these generated accessors.

        Supported declarations:
        - attr_reader: Creates getter only
        - attr_writer: Creates setter only
        - attr_accessor: Creates both getter and setter

        Args:
            call_node: AST node representing the attr_* method call
            access: Access modifier (public, private, protected)

        Returns:
            List of FieldInfo objects representing the generated instance variables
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

    def _extract_included_modules(self, children: List[Node]) -> List[str]:
        """
        Extract modules that are included or extended into the class.

        Ruby mixins are included via `include ModuleName` or `extend ModuleName`.
        This method finds these declarations and extracts the module names.

        Args:
            children: List of AST child nodes to search

        Returns:
            List of strings in format "include ModuleName" or "extend ModuleName"
        """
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

    def _extract_singleton_class_members(
        self,
        singleton_node: Node
    ) -> Tuple[List[FunctionInfo], List[FieldInfo]]:
        """
        Extract methods from singleton class (class << self) blocks.

        Ruby singleton classes define class-level methods. This is equivalent to
        `def self.method_name` but allows multiple methods in a single block.

        All extracted methods are marked as static and respect access modifiers
        declared within the singleton class block.

        Args:
            singleton_node: AST node representing the singleton class block

        Returns:
            Tuple of (methods, fields) lists. Fields list is currently always empty.
        """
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

    # Thresholds
    METAPROGRAMMING_SMELL_THRESHOLD = 5  # Flag excessive metaprogramming patterns
    MAX_NESTING_DEPTH = 100  # Prevent stack overflow on deeply nested code

    def get_language(self) -> str:
        return "ruby"

    def extract_classes(self, root, parent_namespace: Optional[str] = None) -> List[ClassInfo]:
        """
        Extract class and module information from class/module definition nodes.
        This includes the class name, doc comments, methods, fields, and base types.
        Modules are treated as classes with kind="module".

        Args:
            root: The AST root node to traverse
            parent_namespace: Parent namespace path (for nested modules/classes)

        Returns:
            List of ClassInfo objects with full namespace paths
        """
        classes = []

        # Extract only direct children to avoid duplication
        # (nested classes will be handled by _extract_nested_classes)
        children = self.get_node_children(root)
        for idx, node in enumerate(children):
            node_type = self.get_node_type(node)
            if node_type == "class":
                class_info = self.extract_class_info(node, children, idx, parent_namespace)
                # Filter out None values (e.g., "class" keyword tokens)
                if class_info is not None:
                    classes.append(class_info)

                    # Extract nested classes within this class
                    namespace = self._build_namespace_path(parent_namespace, class_info.name)
                    nested_classes = self._extract_nested_classes(node, namespace)
                    classes.extend(nested_classes)

            elif node_type == "module":
                module_info = self.extract_module_info(node, children, idx, parent_namespace)
                if module_info is not None:
                    classes.append(module_info)

                    # Extract nested classes/modules within this module
                    namespace = self._build_namespace_path(parent_namespace, module_info.name)
                    nested_classes = self._extract_nested_classes(node, namespace)
                    classes.extend(nested_classes)

        return classes

    def _extract_nested_classes(self, parent_node, parent_namespace: str, depth: int = 0) -> List[ClassInfo]:
        """
        Extract nested classes and modules from within a parent class/module.

        Args:
            parent_node: The parent class/module AST node
            parent_namespace: Full namespace path of the parent
            depth: Current recursion depth (default: 0)

        Returns:
            List of nested ClassInfo objects with full namespace paths
        """
        # Prevent stack overflow on deeply nested code
        if depth > self.MAX_NESTING_DEPTH:
            return []

        nested = []

        # Look for nested classes/modules in the body_statement
        for child in self.get_node_children(parent_node):
            if self.get_node_type(child) == "body_statement":
                body_children = self.get_node_children(child)
                for idx, body_child in enumerate(body_children):
                    body_child_type = self.get_node_type(body_child)

                    if body_child_type == "class":
                        class_info = self.extract_class_info(body_child, body_children, idx, parent_namespace)
                        if class_info is not None:
                            nested.append(class_info)

                            # Recursively extract deeper nesting
                            deeper_nested = self._extract_nested_classes(
                                body_child,
                                self._build_namespace_path(parent_namespace, class_info.name),
                                depth + 1
                            )
                            nested.extend(deeper_nested)

                    elif body_child_type == "module":
                        module_info = self.extract_module_info(body_child, body_children, idx, parent_namespace)
                        if module_info is not None:
                            nested.append(module_info)

                            # Recursively extract deeper nesting
                            deeper_nested = self._extract_nested_classes(
                                body_child,
                                self._build_namespace_path(parent_namespace, module_info.name),
                                depth + 1
                            )
                            nested.extend(deeper_nested)

        return nested

    def _build_namespace_path(self, parent_namespace: Optional[str], name: str) -> str:
        """
        Build a full namespace path using Ruby's :: separator.

        Args:
            parent_namespace: Parent namespace path (e.g., "Module::Submodule")
            name: Current class/module name

        Returns:
            Full namespace path (e.g., "Module::Submodule::Class")
        """
        if parent_namespace:
            return f"{parent_namespace}::{name}"
        return name

    def extract_functions(self, root) -> List[FunctionInfo]:
        """
        Extract function information from method definition nodes.
        This includes both instance methods and class methods (singleton_method).
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            node_type = self.get_node_type(node)
            if node_type in {"method", "singleton_method"} and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions

    def extract_class_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        parent_namespace: Optional[str] = None
    ) -> Optional[ClassInfo]:
        """
        Extract class information from a class definition node.

        Uses RubyClassInfoBuilder for consistent extraction pattern.

        Args:
            node: The class definition AST node
            siblings: Sibling nodes for context
            idx: Index in siblings list
            parent_namespace: Parent namespace path (e.g., "Module::Submodule")

        Returns:
            ClassInfo with full namespace path set
        """
        builder = RubyClassInfoBuilder(self).with_config(RUBY_CLASS_CONFIG)
        class_info: Optional[ClassInfo] = builder.extract(node, siblings, idx)
        if class_info:
            class_info.kind = "class"
            # Set full namespace path
            if parent_namespace:
                # Store parent namespace separately from mixins
                # Update namespace to store full path instead of mixins
                class_info.namespace = parent_namespace

            # Detect framework patterns in this class
            framework_patterns = self._detect_class_framework_patterns(node)
            if framework_patterns and framework_patterns.total_count > 0:
                # Store pattern information in attributes field
                if class_info.attributes is None:
                    class_info.attributes = []

                # Add pattern summaries as attributes
                for pattern in framework_patterns.all_patterns:
                    pattern_str = f"{pattern.method_name}({', '.join(pattern.arguments)})"
                    class_info.attributes.append(pattern_str)

        return class_info

    def extract_module_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        parent_namespace: Optional[str] = None
    ) -> Optional[ClassInfo]:
        """
        Extract module information from a module definition node.

        Modules in Ruby are similar to mixins/interfaces. We treat them as
        classes with kind="module" for consistency.

        Args:
            node: The module definition AST node
            siblings: Sibling nodes for context
            idx: Index in siblings list
            parent_namespace: Parent namespace path (e.g., "Module::Submodule")

        Returns:
            ClassInfo with full namespace path set
        """
        builder = RubyClassInfoBuilder(self).with_config(RUBY_CLASS_CONFIG)
        module_info: Optional[ClassInfo] = builder.extract(node, siblings, idx)
        if module_info:
            module_info.kind = "module"
            # Set full namespace path
            if parent_namespace:
                # Store parent namespace separately from mixins
                module_info.namespace = parent_namespace

            # Detect framework patterns in this module
            framework_patterns = self._detect_class_framework_patterns(node)
            if framework_patterns and framework_patterns.total_count > 0:
                # Store pattern information in attributes field
                if module_info.attributes is None:
                    module_info.attributes = []

                # Add pattern summaries as attributes
                for pattern in framework_patterns.all_patterns:
                    pattern_str = f"{pattern.method_name}({', '.join(pattern.arguments)})"
                    module_info.attributes.append(pattern_str)

        return module_info

    def extract_function_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> FunctionInfo:
        """
        Extract function information from a method definition node.

        Uses BaseAnalyzer helper methods for consistency.
        Marks singleton_method nodes (class methods) as static.
        Supports Ruby 3.0+ endless method definitions (def method = expression).
        Extracts YARD type hints for parameters and return values.
        """
        func_name = ""
        parameters = []
        is_endless = False

        # Check if this is a class method (singleton_method node)
        node_type = self.get_node_type(node)
        is_static = (node_type == "singleton_method")

        # Get method name and detect endless method syntax
        children = self.get_node_children(node)
        for child in children:
            child_type = self.get_node_type(child)
            # Check for endless method marker (= token)
            if child_type == "=":
                is_endless = True
            # For singleton_method, skip the 'self' or class name prefix
            # and get the actual method identifier
            if child_type == "identifier":
                func_name = self.get_text(child)
                # Don't break yet - need to check for = token
            # For singleton methods like "def self.method_name", there might be
            # other node types before the identifier
            elif child_type in {"self", "constant"}:
                continue

        # Extract documentation and parse YARD type hints first
        doc_text = self.get_doc_comment(node)
        doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

        # Parse YARD types from documentation
        param_types, return_type, _ = self._parse_yard_types(doc_text)

        # Get parameters from parameters list and create with YARD types
        for child in children:
            if self.get_node_type(child) == "method_parameters":
                param_children = self.get_node_children(child)
                for param in param_children:
                    if self.get_node_type(param) == "identifier":
                        param_name = self.get_text(param)
                        parameters.append(MethodParameter(
                            name=param_name,
                            type=param_types.get(param_name),  # Get type from YARD if available
                        ))

        # Build signature - for endless methods, note this in attributes
        signature = self.get_text(node)
        attributes = []
        if is_endless:
            attributes.append("endless_method")

        return FunctionInfo(
            name=func_name,
            parameters=parameters,
            return_type=return_type,  # Set from YARD documentation
            doc=doc,
            signature=signature,
            metrics={},  # Metrics will be calculated later in analyze()
            is_static=is_static,
            attributes=attributes if attributes else None,
        )

    def get_doc_comment(self, node: Node) -> str:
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

    def _extract_comment_text(self, comment_node: Node) -> str:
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

    def get_class_node_types(self) -> List[str]:
        """Return Ruby class and module node types."""
        return ["class", "module"]

    def _parse_yard_types(self, doc_text: Optional[str]) -> Tuple[Dict[str, str], Optional[str], Optional[str]]:
        """
        Parse YARD documentation to extract parameter types, return type, and yield type.

        Supports YARD tags:
        - @param name [Type] description
        - @return [Type] description
        - @yield [Type] description
        - @option hash [Type] :key description

        Handles complex types including:
        - Simple types: String, Integer, Boolean
        - Multiple types: String, Integer, nil
        - Generic types: Array<String>, Hash<Symbol, Object>
        - Nested generics: Hash<String, Array<Hash<Symbol, Integer>>>
        - Duck typing: #read, #write
        - Special types: void, self, nil

        Args:
            doc_text: YARD documentation string

        Returns:
            Tuple of (param_types_dict, return_type, yield_type)
            - param_types_dict: Dict mapping parameter names to type strings
            - return_type: Return type string or None
            - yield_type: Yield type string or None
        """
        if not doc_text:
            return {}, None, None

        param_types: Dict[str, str] = {}
        return_type: Optional[str] = None
        yield_type: Optional[str] = None

        # Parse @param tags: @param name [Type] description
        # Pattern handles types with spaces, commas, generics, etc.
        param_pattern = r'@param\s+(\w+)\s+\[([^\]]+)\]'
        for match in re.finditer(param_pattern, doc_text):
            param_name = match.group(1)
            param_type = match.group(2).strip()
            param_types[param_name] = param_type

        # Parse @option tags: @option hash [Type] :key description
        # These create pseudo-parameters for hash options
        option_pattern = r'@option\s+\w+\s+\[([^\]]+)\]\s+:(\w+)'
        for match in re.finditer(option_pattern, doc_text):
            option_type = match.group(1).strip()
            option_key = match.group(2)
            param_types[option_key] = option_type

        # Parse @return tag: @return [Type] description
        return_pattern = r'@return\s+\[([^\]]+)\]'
        return_match = re.search(return_pattern, doc_text)
        if return_match:
            return_type = return_match.group(1).strip()

        # Parse @yield tag: @yield [Type] description
        yield_pattern = r'@yield\s+\[([^\]]+)\]'
        yield_match = re.search(yield_pattern, doc_text)
        if yield_match:
            yield_type = yield_match.group(1).strip()

        return param_types, return_type, yield_type

    def extract_dependencies(self) -> List[str]:
        """
        Extract dependencies from Ruby code.

        Uses RubyDependencyExtractor to find:
        - require statements
        - require_relative statements
        - gem declarations
        - include/extend statements (mixins)

        Returns:
            List of dependency names (strings)
        """
        from code_analysis.language_extractors.dependency_ruby import RubyDependencyExtractor

        extractor = RubyDependencyExtractor(self.code)
        dependencies = extractor.extract()
        # Return just the names as strings
        return [dep.name for dep in dependencies]

    def extract_refinements(self, root) -> List[RefinementInfo]:
        """
        Extract refinement blocks from Ruby code.

        Refinements provide a way to extend classes in a controlled, lexically-scoped manner.
        They are defined using `refine` within a module and activated with `using`.

        Uses RubyRefinementExtractor to handle refinement extraction logic.

        Returns:
            List of RefinementInfo objects containing refinement details
        """
        from code_analysis.language_extractors.refinement_ruby import RubyRefinementExtractor

        extractor = RubyRefinementExtractor(self.code, self)
        return extractor.extract_refinements(root)

    def _detect_class_framework_patterns(self, node: Any) -> Optional[FrameworkPatternsResult]:
        """
        Detect framework patterns within a class or module definition.

        Args:
            node: The class/module definition AST node

        Returns:
            FrameworkPatternsResult with detected patterns, or None if detection fails
        """
        try:
            detector = RubyFrameworkPatternDetector(self.code)
            return detector.detect_all_patterns(node)
        except (AttributeError, ValueError, TypeError, KeyError, IndexError):
            # Silently fail if pattern detection fails
            return None

    def analyze(self):
        """
        Perform complete Ruby analysis including refinements, dependencies, and metaprogramming detection.

        Extends base analyzer to detect and track Ruby refinements, dependencies, and metaprogramming patterns.

        Returns:
            FileAnalysisResult with refinements, dependencies, and metaprogramming_patterns fields populated
        """
        # Call base analyze method
        result = super().analyze()

        # Extract refinements
        self._safe_extract(
            result,
            lambda: self.extract_refinements(self.ast),
            'refinements',
            'Refinement extraction failed'
        )

        # Extract dependencies
        self._safe_extract(
            result,
            self.extract_dependencies,
            'dependencies',
            'Dependency extraction failed'
        )

        # Detect metaprogramming patterns
        try:
            from code_analysis.analyzers.ruby_utils import RubyMetaprogrammingDetector

            detector = RubyMetaprogrammingDetector(self.code)
            metaprogramming_info = detector.detect_all_patterns(self.ast)

            # Convert to dict for storage in result
            result.metaprogramming_patterns = {
                "define_method_count": metaprogramming_info.define_method_count,
                "method_missing_count": metaprogramming_info.method_missing_count,
                "eval_count": metaprogramming_info.eval_count,
                "send_count": metaprogramming_info.send_count,
                "total_patterns": metaprogramming_info.total_patterns,
                "define_method_locations": metaprogramming_info.define_method_locations,
                "method_missing_locations": metaprogramming_info.method_missing_locations,
                "eval_locations": metaprogramming_info.eval_locations,
                "send_locations": metaprogramming_info.send_locations,
            }

            # Add code smell if excessive metaprogramming detected
            if metaprogramming_info.total_patterns > self.METAPROGRAMMING_SMELL_THRESHOLD:
                smell_msg = (
                    f"Excessive metaprogramming detected: {metaprogramming_info.total_patterns} patterns found. "
                    f"Consider refactoring to use more explicit code. "
                    f"(define_method: {metaprogramming_info.define_method_count}, "
                    f"method_missing: {metaprogramming_info.method_missing_count}, "
                    f"eval: {metaprogramming_info.eval_count}, "
                    f"send: {metaprogramming_info.send_count})"
                )
                result.code_smells.append(smell_msg)
        except (AttributeError, ValueError, TypeError, KeyError, IndexError, ImportError) as e:
            # Don't fail analysis if metaprogramming detection fails
            result.errors.append(f"Metaprogramming detection failed: {str(e)}")  # pylint: disable=no-member

        return result

    def _safe_extract(
        self,
        result,
        extraction_func: Callable,
        field_name: str,
        error_prefix: str
    ) -> Optional[Any]:
        """
        Safely execute an extraction function with error handling.

        Args:
            result: Analysis result to store errors in
            extraction_func: Function to execute
            field_name: Name of field to set on result
            error_prefix: Prefix for error messages

        Returns:
            Extracted data or None on failure
        """
        try:
            extracted_data = extraction_func()
            setattr(result, field_name, extracted_data)
            return extracted_data
        except (AttributeError, ValueError, TypeError, KeyError, IndexError) as e:
            result.errors.append(f"{error_prefix}: {str(e)}")
            return None