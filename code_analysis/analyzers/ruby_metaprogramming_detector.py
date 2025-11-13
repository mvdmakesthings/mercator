"""
Ruby Metaprogramming Pattern Detector.

Detects and tracks common metaprogramming patterns in Ruby code:
- define_method: Dynamic method definitions
- method_missing: Dynamic method dispatch
- eval/class_eval/instance_eval: Code evaluation patterns
- send/public_send: Dynamic method invocation

These patterns are powerful but can introduce complexity and make code harder to understand.
Excessive use may indicate code smells.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Set
from tree_sitter import Node


@dataclass
class MetaprogrammingLocation:
    """Location information for a metaprogramming pattern occurrence."""
    line: int
    column: int
    context: Optional[str] = None  # Surrounding code context


@dataclass
class MetaprogrammingInfo:
    """
    Information about metaprogramming patterns detected in Ruby code.

    Attributes:
        define_method_count: Number of define_method calls found
        define_method_locations: Locations where define_method is used
        method_missing_count: Number of method_missing definitions found
        method_missing_locations: Locations where method_missing is defined
        eval_count: Number of eval/class_eval/instance_eval calls found
        eval_locations: Locations where eval patterns are used
        send_count: Number of send/public_send calls found
        send_locations: Locations where dynamic send is used
        total_patterns: Total count of all metaprogramming patterns
        has_excessive_metaprogramming: True if pattern count exceeds threshold
    """
    define_method_count: int = 0
    define_method_locations: List[MetaprogrammingLocation] = field(default_factory=list)
    method_missing_count: int = 0
    method_missing_locations: List[MetaprogrammingLocation] = field(default_factory=list)
    eval_count: int = 0
    eval_locations: List[MetaprogrammingLocation] = field(default_factory=list)
    send_count: int = 0
    send_locations: List[MetaprogrammingLocation] = field(default_factory=list)

    @property
    def total_patterns(self) -> int:
        """Total count of all metaprogramming patterns detected."""
        return (self.define_method_count +
                self.method_missing_count +
                self.eval_count +
                self.send_count)

    @property
    def has_excessive_metaprogramming(self, threshold: int = 5) -> bool:
        """
        Check if metaprogramming usage is excessive.

        Args:
            threshold: Maximum acceptable pattern count (default: 5)

        Returns:
            True if total patterns exceed threshold
        """
        return self.total_patterns > threshold


class RubyMetaprogrammingDetector:
    """
    Detector for Ruby metaprogramming patterns using Tree-sitter AST analysis.

    Provides methods to detect common metaprogramming patterns that can make
    code harder to understand and maintain when used excessively.
    """

    # Metaprogramming pattern identifiers
    EVAL_METHODS: Set[str] = {"eval", "class_eval", "instance_eval", "module_eval"}
    SEND_METHODS: Set[str] = {"send", "__send__", "public_send"}

    def __init__(self, source_code: str):
        """
        Initialize the detector with source code.

        Args:
            source_code: Ruby source code to analyze
        """
        self.source_code = source_code
        self.source_lines = source_code.split('\n')

    def detect_all_patterns(self, ast_root: Node) -> MetaprogrammingInfo:
        """
        Detect all metaprogramming patterns in the AST.

        Args:
            ast_root: Root node of the Tree-sitter AST

        Returns:
            MetaprogrammingInfo with counts and locations of all patterns
        """
        info = MetaprogrammingInfo()

        # Detect all pattern types
        self._detect_define_method(ast_root, info)
        self._detect_method_missing(ast_root, info)
        self._detect_eval_patterns(ast_root, info)
        self._detect_send_usage(ast_root, info)

        return info

    def _detect_define_method(self, node: Node, info: MetaprogrammingInfo) -> None:
        """
        Detect define_method calls in the AST.

        Pattern: define_method(:method_name) { ... }

        Args:
            node: AST node to search from
            info: MetaprogrammingInfo to populate
        """
        self._find_method_calls(node, "define_method", info.define_method_locations)
        info.define_method_count = len(info.define_method_locations)

    def _detect_method_missing(self, node: Node, info: MetaprogrammingInfo) -> None:
        """
        Detect method_missing definitions in the AST.

        Pattern: def method_missing(method_name, *args, &block) ... end

        Args:
            node: AST node to search from
            info: MetaprogrammingInfo to populate
        """
        self._find_method_definitions(node, "method_missing", info.method_missing_locations)
        info.method_missing_count = len(info.method_missing_locations)

    def _detect_eval_patterns(self, node: Node, info: MetaprogrammingInfo) -> None:
        """
        Detect eval, class_eval, instance_eval, module_eval calls.

        Patterns:
        - eval("code_string")
        - class_eval { ... }
        - instance_eval { ... }
        - module_eval { ... }

        Args:
            node: AST node to search from
            info: MetaprogrammingInfo to populate
        """
        for eval_method in self.EVAL_METHODS:
            self._find_method_calls(node, eval_method, info.eval_locations)
        info.eval_count = len(info.eval_locations)

    def _detect_send_usage(self, node: Node, info: MetaprogrammingInfo) -> None:
        """
        Detect send, __send__, public_send calls.

        Patterns:
        - obj.send(:method_name, arg1, arg2)
        - obj.public_send(:method_name)
        - obj.__send__(:method_name)

        Args:
            node: AST node to search from
            info: MetaprogrammingInfo to populate
        """
        for send_method in self.SEND_METHODS:
            self._find_method_calls(node, send_method, info.send_locations)
        info.send_count = len(info.send_locations)

    def _find_method_calls(
        self,
        node: Node,
        method_name: str,
        locations: List[MetaprogrammingLocation]
    ) -> None:
        """
        Recursively find all calls to a specific method in the AST.

        Args:
            node: AST node to search from
            method_name: Name of the method to find
            locations: List to append found locations to
        """
        # Check if this is a call node
        if node.type == "call":
            # Look for identifier child matching method_name
            for child in node.children:
                if child.type == "identifier":
                    identifier_text = self.source_code[child.start_byte:child.end_byte]
                    if identifier_text == method_name:
                        # Found a match - record location
                        location = MetaprogrammingLocation(
                            line=node.start_point[0] + 1,  # Convert to 1-based
                            column=node.start_point[1],
                            context=self._get_context(node)
                        )
                        locations.append(location)
                        break

        # Recursively search children
        for child in node.children:
            self._find_method_calls(child, method_name, locations)

    def _find_method_definitions(
        self,
        node: Node,
        method_name: str,
        locations: List[MetaprogrammingLocation]
    ) -> None:
        """
        Recursively find all definitions of a specific method in the AST.

        Args:
            node: AST node to search from
            method_name: Name of the method to find
            locations: List to append found locations to
        """
        # Check if this is a method definition node
        if node.type in {"method", "singleton_method"}:
            # Look for identifier child matching method_name
            for child in node.children:
                if child.type == "identifier":
                    identifier_text = self.source_code[child.start_byte:child.end_byte]
                    if identifier_text == method_name:
                        # Found a match - record location
                        location = MetaprogrammingLocation(
                            line=node.start_point[0] + 1,  # Convert to 1-based
                            column=node.start_point[1],
                            context=self._get_context(node)
                        )
                        locations.append(location)
                        break

        # Recursively search children
        for child in node.children:
            self._find_method_definitions(child, method_name, locations)

    def _get_context(self, node: Node, max_length: int = 80) -> str:
        """
        Extract context string from AST node.

        Args:
            node: AST node to extract context from
            max_length: Maximum context string length

        Returns:
            Context string (truncated if necessary)
        """
        try:
            # Get the line containing this node
            line_number = node.start_point[0]
            if 0 <= line_number < len(self.source_lines):
                context = self.source_lines[line_number].strip()
                if len(context) > max_length:
                    context = context[:max_length - 3] + "..."
                return context
        except (IndexError, AttributeError):
            pass
        return ""

    @staticmethod
    def should_flag_as_smell(info: MetaprogrammingInfo, threshold: int = 5) -> bool:
        """
        Determine if metaprogramming usage should be flagged as a code smell.

        Criteria for flagging:
        - Total patterns exceed threshold (default: 5)
        - Multiple method_missing definitions (indicates complexity)
        - Excessive eval usage (security risk)

        Args:
            info: MetaprogrammingInfo to evaluate
            threshold: Maximum acceptable total pattern count

        Returns:
            True if usage should be flagged as a code smell
        """
        # Check total pattern count
        if info.total_patterns > threshold:
            return True

        # Multiple method_missing is unusual and complex
        if info.method_missing_count > 1:
            return True

        # Excessive eval usage (security concern)
        if info.eval_count > 3:
            return True

        return False

    @staticmethod
    def get_smell_description(info: MetaprogrammingInfo) -> Optional[str]:
        """
        Generate a code smell description if metaprogramming is excessive.

        Args:
            info: MetaprogrammingInfo to evaluate

        Returns:
            Description string if smell detected, None otherwise
        """
        if not RubyMetaprogrammingDetector.should_flag_as_smell(info):
            return None

        parts = []

        if info.total_patterns > 5:
            parts.append(f"Excessive metaprogramming ({info.total_patterns} patterns)")

        if info.define_method_count > 3:
            parts.append(f"Heavy use of define_method ({info.define_method_count} occurrences)")

        if info.method_missing_count > 1:
            parts.append(f"Multiple method_missing definitions ({info.method_missing_count})")

        if info.eval_count > 3:
            parts.append(f"Excessive eval usage ({info.eval_count} occurrences, security risk)")

        if info.send_count > 5:
            parts.append(f"Heavy use of dynamic send ({info.send_count} occurrences)")

        if parts:
            return "; ".join(parts)

        return None
