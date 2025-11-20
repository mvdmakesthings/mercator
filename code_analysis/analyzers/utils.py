"""
Shared utility classes for language analyzers.

This module provides reusable utilities for common AST manipulation patterns
across multiple language analyzers, reducing code duplication and improving
maintainability.
"""

import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterator, List, Optional, Set


class ASTValidation:
    """
    Common AST node validation utilities.

    Provides reusable validation checks to reduce duplication across analyzers.
    """

    @staticmethod
    def has_children(node: Any) -> bool:
        """
        Check if node has children attribute.

        Args:
            node: AST node to check

        Returns:
            True if node has children, False otherwise
        """
        return node is not None and hasattr(node, "children")

    @staticmethod
    def is_valid_node(node: Any) -> bool:
        """
        Check if node is valid (not None and has required attributes).

        Args:
            node: AST node to check

        Returns:
            True if node is valid, False otherwise
        """
        return node is not None and hasattr(node, "type")

    @staticmethod
    def validate_analyzer_config(config: Any, required_fields: Set[str]) -> bool:
        """
        Validate analyzer configuration has required fields.

        Args:
            config: Configuration object to validate
            required_fields: Set of field names that must be present

        Returns:
            True if all required fields present, False otherwise
        """
        if config is None:
            return False

        for field in required_fields:
            if not hasattr(config, field):
                return False

        return True


class NodeTypeMatcher:
    """
    Utility for type-safe node type checking in AST traversal.

    Provides consistent methods for checking node types without repeatedly
    accessing node.type directly. Handles edge cases like None nodes.

    Example:
        >>> if NodeTypeMatcher.is_type(node, "class_definition"):
        >>>     process_class(node)
        >>>
        >>> if NodeTypeMatcher.is_any_of(node, {"method", "function"}):
        >>>     process_callable(node)
    """

    @staticmethod
    def is_type(node: Any, type_name: str) -> bool:
        """
        Check if node matches a specific type.

        Args:
            node: AST node to check (can be None)
            type_name: Expected node type string

        Returns:
            True if node exists and matches type, False otherwise

        Example:
            >>> NodeTypeMatcher.is_type(node, "identifier")
        """
        if node is None:
            return False
        return getattr(node, "type", None) == type_name

    @staticmethod
    def is_any_of(node: Any, type_names: Set[str]) -> bool:
        """
        Check if node matches any of the given types.

        Args:
            node: AST node to check (can be None)
            type_names: Set of acceptable node type strings

        Returns:
            True if node exists and matches any type, False otherwise

        Example:
            >>> NodeTypeMatcher.is_any_of(node, {"class", "struct", "interface"})
        """
        if node is None:
            return False
        return getattr(node, "type", None) in type_names

    @staticmethod
    def matches_pattern(node: Any, pattern: str) -> bool:
        """
        Check if node type matches a regex pattern.

        Useful for matching variations like "method_*" or "*_declaration".

        Args:
            node: AST node to check (can be None)
            pattern: Regular expression pattern to match

        Returns:
            True if node exists and type matches pattern, False otherwise

        Example:
            >>> # Match method_declaration, method_definition, method_invocation
            >>> NodeTypeMatcher.matches_pattern(node, r"method_\\w+")
        """
        if node is None:
            return False
        node_type = getattr(node, "type", None)
        if node_type is None:
            return False
        return re.match(pattern, node_type) is not None


class TreeWalker:
    """
    Generic AST tree traversal utilities.

    Provides higher-level tree walking patterns that can be composed with
    custom predicates for filtering nodes during traversal.

    Example:
        >>> # Find all method nodes in the tree
        >>> methods = TreeWalker.find_nodes_by_type(root, {"method_declaration"})
        >>>
        >>> # Walk with custom filter
        >>> for node in TreeWalker.walk_with_filter(root, lambda n: n.start_byte > 100):
        >>>     process_node(node)
    """

    @staticmethod
    def walk_with_filter(
        root: Any,
        predicate: Callable[[Any], bool],
        include_root: bool = True
    ) -> Iterator[Any]:
        """
        Walk tree with custom filter predicate.

        Performs depth-first traversal, yielding only nodes that match the predicate.

        Args:
            root: Root node to start traversal
            predicate: Function that returns True for nodes to yield
            include_root: Whether to apply predicate to root node

        Yields:
            Nodes that satisfy the predicate

        Example:
            >>> # Find all nodes after line 50
            >>> predicate = lambda n: n.start_point[0] > 50
            >>> for node in TreeWalker.walk_with_filter(root, predicate):
            >>>     print(node.type)
        """
        if root is None:
            return

        # Check root node
        if include_root and predicate(root):
            yield root

        # Recursively walk children
        children = getattr(root, "children", [])
        for child in children:
            yield from TreeWalker.walk_with_filter(child, predicate, include_root=True)

    @staticmethod
    def find_nodes_by_type(root: Any, node_types: Set[str]) -> List[Any]:
        """
        Find all nodes matching given types.

        Convenience method for finding nodes by type without writing predicates.

        Args:
            root: Root node to start traversal
            node_types: Set of node type strings to find

        Returns:
            List of matching nodes

        Example:
            >>> # Find all classes and interfaces
            >>> types = {"class_declaration", "interface_declaration"}
            >>> classes = TreeWalker.find_nodes_by_type(root, types)
        """
        if root is None:
            return []

        predicate = lambda n: NodeTypeMatcher.is_any_of(n, node_types)
        return list(TreeWalker.walk_with_filter(root, predicate))

    @staticmethod
    def find_first_child(node: Any, node_type: str) -> Optional[Any]:
        """
        Find first direct child matching type.

        Only searches immediate children, not descendants.

        Args:
            node: Parent node to search
            node_type: Type of child to find

        Returns:
            First matching child node, or None if not found

        Example:
            >>> # Find parameter list in function
            >>> params = TreeWalker.find_first_child(func_node, "parameter_list")
        """
        if node is None:
            return None

        children = getattr(node, "children", [])
        for child in children:
            if NodeTypeMatcher.is_type(child, node_type):
                return child
        return None

    @staticmethod
    def find_all_children(node: Any, node_types: Set[str]) -> List[Any]:
        """
        Find all direct children matching any of the given types.

        Only searches immediate children, not descendants.

        Args:
            node: Parent node to search
            node_types: Set of types to find

        Returns:
            List of matching child nodes

        Example:
            >>> # Find all modifiers
            >>> modifiers = TreeWalker.find_all_children(node, {"public", "static", "abstract"})
        """
        if node is None:
            return []

        children = getattr(node, "children", [])
        return [child for child in children if NodeTypeMatcher.is_any_of(child, node_types)]

    @staticmethod
    def iterate_children_with_type(
        node: Any,
        get_node_type_fn: Callable[[Any], str]
    ) -> Iterator[tuple[Any, str]]:
        """
        Iterate through children, yielding (child, child_type) tuples.

        Reduces duplication of the common pattern:
            for child in get_node_children(node):
                child_type = get_node_type(child)
                ...

        Args:
            node: Parent node
            get_node_type_fn: Function to get node type (e.g., analyzer.get_node_type)

        Yields:
            Tuples of (child_node, child_type_string)

        Example:
            >>> for child, child_type in TreeWalker.iterate_children_with_type(node, analyzer.get_node_type):
            >>>     if child_type == "identifier":
            >>>         process_identifier(child)
        """
        if node is None:
            return

        children = getattr(node, "children", [])
        for child in children:
            yield child, get_node_type_fn(child)


class ModifierExtractor:
    """
    Extract and parse modifiers/attributes from AST nodes.

    Provides a generic way to extract language modifiers (public, static, abstract, etc.)
    from various AST structures using configurable mappings.

    Example:
        >>> # Extract C# modifiers
        >>> mapping = {
        >>>     "public": "access",
        >>>     "abstract": "is_abstract",
        >>>     "static": "is_static"
        >>> }
        >>> mods = ModifierExtractor.extract_modifiers(node, mapping, analyzer.get_text)
        >>> # Returns: {"access": "public", "is_abstract": True, "is_static": False}
    """

    @staticmethod
    def extract_modifiers(
        node: Any,
        modifier_mapping: Dict[str, str],
        get_text_fn: Callable[[Any], str]
    ) -> Dict[str, Any]:
        """
        Extract modifiers based on mapping.

        Walks through node's children looking for modifier nodes, and maps
        their text values to output fields based on the provided mapping.

        Args:
            node: AST node to extract from
            modifier_mapping: Maps modifier text to field names.
                Example: {
                    "public": "access",      # String modifiers
                    "abstract": "is_abstract",  # Boolean flags
                    "static": "is_static"
                }
            get_text_fn: Function to extract text from nodes
                (e.g., analyzer.get_text)

        Returns:
            Dictionary of extracted modifier values. Boolean fields default to False,
            string fields are set to the modifier text when found.

        Example:
            >>> # For C# with node containing "public static" modifiers:
            >>> mapping = {
            >>>     "public": "access", "private": "access", "protected": "access",
            >>>     "static": "is_static", "abstract": "is_abstract"
            >>> }
            >>> result = ModifierExtractor.extract_modifiers(node, mapping, get_text)
            >>> # result = {"access": "public", "is_static": True, "is_abstract": False}
        """
        if node is None or not modifier_mapping:
            return {}

        # Initialize result with default values
        result: Dict[str, Any] = {}

        # Determine which fields are boolean vs string based on usage
        # If multiple modifiers map to same field, it's a string (like access)
        # If single modifier maps to field, it's boolean (like is_abstract)
        field_types: Dict[str, str] = {}
        for field_name in modifier_mapping.values():
            if field_name not in field_types:
                # Count how many modifiers map to this field
                count = sum(1 for v in modifier_mapping.values() if v == field_name)
                field_types[field_name] = "string" if count > 1 else "boolean"

        # Initialize defaults
        for field_name, field_type in field_types.items():
            if field_type == "boolean":
                result[field_name] = False
            # String fields start as None and get set when found

        # Extract modifiers from children
        children = getattr(node, "children", [])
        for child in children:
            # Check if this is a modifier node
            if NodeTypeMatcher.is_type(child, "modifier"):
                modifier_text = get_text_fn(child).strip()

                # Check if this modifier is in our mapping
                if modifier_text in modifier_mapping:
                    field_name = modifier_mapping[modifier_text]
                    field_type = field_types.get(field_name, "string")

                    if field_type == "boolean":
                        result[field_name] = True
                    else:
                        # For string fields (like access), set the value
                        result[field_name] = modifier_text

        return result


class FieldExtractor:
    """
    Unified field extraction from constructors/initializers.

    Extracts instance field assignments from constructor methods across
    different languages (self.field in Python, this.field in JavaScript, etc.).

    Example:
        >>> # Python: Extract fields from __init__
        >>> fields = FieldExtractor.extract_instance_fields(
        >>>     node=init_node,
        >>>     instance_prefix="self.",
        >>>     assignment_node_types={"assignment"},
        >>>     get_text_fn=analyzer.get_text,
        >>>     get_node_type_fn=analyzer.get_node_type,
        >>>     get_node_children_fn=analyzer.get_node_children
        >>> )
        >>> # Returns: ["name", "age", "email"]  (without "self." prefix)
    """

    @staticmethod
    def extract_instance_fields(
        node: Any,
        instance_prefix: str,
        assignment_node_types: Set[str],
        get_text_fn: Callable[[Any], str],
        get_node_type_fn: Callable[[Any], str],
        get_node_children_fn: Callable[[Any], List[Any]]
    ) -> List[str]:
        """
        Extract field names from constructor/initializer assignments.

        Searches for assignments like "self.field = value" or "this.field = value"
        in constructor bodies and returns the field names without the prefix.

        Args:
            node: AST node (constructor/init method)
            instance_prefix: Prefix for instance variables ("self." or "this.")
            assignment_node_types: Set of node types representing assignments
                (e.g., {"assignment", "assignment_expression"})
            get_text_fn: Function to extract text from nodes
            get_node_type_fn: Function to get node type
            get_node_children_fn: Function to get node children

        Returns:
            List of field names (without prefix, no duplicates)

        Example:
            >>> # JavaScript constructor
            >>> fields = FieldExtractor.extract_instance_fields(
            >>>     node=constructor,
            >>>     instance_prefix="this.",
            >>>     assignment_node_types={"assignment_expression"},
            >>>     get_text_fn=lambda n: code[n.start_byte:n.end_byte],
            >>>     get_node_type_fn=lambda n: n.type,
            >>>     get_node_children_fn=lambda n: n.children
            >>> )
        """
        if node is None:
            return []

        field_names: List[str] = []
        seen_fields: Set[str] = set()

        def walk_for_assignments(n: Any) -> None:
            """Recursively walk node looking for assignments."""
            if n is None:
                return

            node_type = get_node_type_fn(n)

            # Check if this is an assignment node
            if node_type in assignment_node_types:
                # Get the full text of the assignment
                assignment_text = get_text_fn(n)

                # Use regex to find instance field assignments
                # Pattern matches: self.field = or this.field =
                # Handles various spacing: "self.field=", "self.field ="
                escaped_prefix = re.escape(instance_prefix)
                pattern = rf'{escaped_prefix}([a-zA-Z_][a-zA-Z0-9_]*)\s*='
                matches = re.findall(pattern, assignment_text)

                for field_name in matches:
                    if field_name not in seen_fields:
                        seen_fields.add(field_name)
                        field_names.append(field_name)

            # Recursively check children
            for child in get_node_children_fn(n):
                walk_for_assignments(child)

        # Walk the entire constructor/init node
        walk_for_assignments(node)

        return field_names


@dataclass
class ClassExtractionConfig:
    """Configuration for class information extraction."""
    name_node_types: Set[str]
    base_node_types: Set[str]
    body_node_types: Set[str]
    method_node_types: Set[str]
    field_node_types: Set[str]
    namespace_node_types: Optional[Set[str]] = None


class ClassInfoBuilder:
    """
    Builder pattern for extracting ClassInfo from AST nodes.

    Extracts class information using a declarative configuration approach,
    reducing duplication across language analyzers.

    Example:
        >>> from code_analysis.analyzers.utils import ClassInfoBuilder, ClassExtractionConfig
        >>>
        >>> config = ClassExtractionConfig(
        >>>     name_node_types={"identifier"},
        >>>     base_node_types={"base_list"},
        >>>     body_node_types={"declaration_list"},
        >>>     method_node_types={"method_declaration"},
        >>>     field_node_types={"field_declaration"}
        >>> )
        >>>
        >>> builder = ClassInfoBuilder(analyzer).with_config(config)
        >>> class_info = builder.extract(node, siblings, idx)
    """

    def __init__(self, analyzer: Any):
        """
        Initialize with an analyzer instance that provides helper methods.

        Args:
            analyzer: BaseAnalyzer instance with get_text, get_node_type, etc.
        """
        self.analyzer = analyzer
        self.config: Optional[ClassExtractionConfig] = None

    def with_config(self, config: ClassExtractionConfig) -> 'ClassInfoBuilder':
        """
        Set the configuration for extraction.

        Args:
            config: ClassExtractionConfig with node type mappings

        Returns:
            Self for method chaining
        """
        self.config = config
        return self

    def extract(
        self,
        node: Any,
        siblings: List[Any],
        idx: int,
        post_process_method: Optional[Callable[[Any, List[Any], Any], None]] = None
    ) -> Any:
        """
        Extract class information from AST node using configuration.

        Args:
            node: AST node representing the class
            siblings: List of sibling nodes for documentation
            idx: Index in siblings list
            post_process_method: Optional callback to post-process each method.
                Called with (method, fields_list, member_node) to allow field extraction from methods.

        Returns:
            ClassInfo object with extracted information

        Raises:
            ValueError: If configuration not set via with_config()
        """
        # Import here to avoid circular dependency
        from code_analysis.models import ClassInfo

        if not self.config:
            raise ValueError("Configuration must be set via with_config() before extraction")

        class_name = None
        doc = self.analyzer.get_documentation(node, siblings, idx)
        methods: List[Any] = []
        fields: List[Any] = []
        base_types: List[str] = []

        # Iterate through children to extract information
        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Extract class name
            if child_type in self.config.name_node_types:
                class_name = self.analyzer.get_text(child)

            # Extract base classes
            elif child_type in self.config.base_node_types:
                for base in self.analyzer.get_node_children(child):
                    base_type = self.analyzer.get_node_type(base)
                    if base_type in self.config.name_node_types:
                        base_types.append(self.analyzer.get_text(base))

            # Extract members from class body
            elif child_type in self.config.body_node_types:
                for m_idx, member in enumerate(self.analyzer.get_node_children(child)):
                    member_type = self.analyzer.get_node_type(member)

                    if member_type in self.config.method_node_types:
                        method = self.analyzer.extract_function_info(
                            member,
                            self.analyzer.get_node_children(child),
                            m_idx
                        )
                        methods.append(method)

                        # Allow language-specific post-processing (e.g., extract fields from __init__)
                        if post_process_method:
                            post_process_method(method, fields, member)

                    elif member_type in self.config.field_node_types:
                        # Extract field info (language-specific, delegate to analyzer)
                        field = self._extract_field(member, self.analyzer.get_node_children(child), m_idx)
                        if field:
                            fields.append(field)

        return ClassInfo(
            name=class_name or "",
            doc=doc,
            methods=methods,
            fields=fields,
            bases=base_types if base_types else None
        )

    def _extract_field(self, field_node: Any, siblings: List[Any], idx: int) -> Optional[Any]:
        """
        Extract field information from a field node.

        This is a helper that can be overridden for language-specific field extraction.

        Args:
            field_node: AST node representing a field
            siblings: List of sibling nodes for documentation
            idx: Index in siblings list

        Returns:
            FieldInfo object or None
        """
        # Import here to avoid circular dependency
        from code_analysis.models import FieldInfo

        # Basic implementation - get field name from identifier children
        field_name = None
        for child in self.analyzer.get_node_children(field_node):
            if self.analyzer.get_node_type(child) in ["identifier", "property_identifier"]:
                field_name = self.analyzer.get_text(child)
                break

        if field_name:
            return FieldInfo(name=field_name, type=None, doc=None)
        return None
