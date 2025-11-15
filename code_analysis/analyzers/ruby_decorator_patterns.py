"""
Ruby Framework Pattern Detector.

Detects and extracts common Ruby framework patterns from Rails, RSpec, and ActiveRecord:
- Validations: validates, validates_presence_of, validates_uniqueness_of, etc.
- Associations: has_many, belongs_to, has_one, has_and_belongs_to_many
- Callbacks: before_save, after_create, before_validation, after_commit, etc.
- Controller Filters: before_action, after_action, around_action, skip_before_action
- RSpec Patterns: describe, context, let, subject, before, after
- Concern Patterns: include, extend, class_methods
- Scopes: scope, default_scope
- Delegations: delegate, delegate_missing_to

These patterns are framework-specific decorators that configure behavior and
help understand the architecture and framework usage in Ruby applications.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Set, Dict, Any
from tree_sitter import Node


@dataclass
class FrameworkPatternInfo:
    """
    Information about a detected framework pattern.

    Attributes:
        pattern_type: Category of pattern (validation, association, callback, filter, test_helper, concern, scope)
        method_name: The specific method used (validates, has_many, etc.)
        arguments: Arguments passed to the pattern (field names, options)
        location: Location information (line, column)
        context: Optional code context around the pattern
    """
    pattern_type: str
    method_name: str
    arguments: List[str] = field(default_factory=list)
    line: Optional[int] = None
    column: Optional[int] = None
    context: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "pattern_type": self.pattern_type,
            "method_name": self.method_name,
            "arguments": self.arguments,
            "line": self.line,
            "column": self.column,
            "context": self.context,
        }


@dataclass
class FrameworkPatternsResult:
    """
    Result of framework pattern detection.

    Contains all detected patterns organized by type and provides
    summary statistics.
    """
    validations: List[FrameworkPatternInfo] = field(default_factory=list)
    associations: List[FrameworkPatternInfo] = field(default_factory=list)
    callbacks: List[FrameworkPatternInfo] = field(default_factory=list)
    filters: List[FrameworkPatternInfo] = field(default_factory=list)
    test_helpers: List[FrameworkPatternInfo] = field(default_factory=list)
    concerns: List[FrameworkPatternInfo] = field(default_factory=list)
    scopes: List[FrameworkPatternInfo] = field(default_factory=list)
    delegations: List[FrameworkPatternInfo] = field(default_factory=list)

    @property
    def all_patterns(self) -> List[FrameworkPatternInfo]:
        """Get all detected patterns as a single list."""
        return (
            self.validations +
            self.associations +
            self.callbacks +
            self.filters +
            self.test_helpers +
            self.concerns +
            self.scopes +
            self.delegations
        )

    @property
    def total_count(self) -> int:
        """Total number of patterns detected."""
        return len(self.all_patterns)

    @property
    def summary(self) -> Dict[str, int]:
        """Summary counts by pattern type."""
        return {
            "validations": len(self.validations),
            "associations": len(self.associations),
            "callbacks": len(self.callbacks),
            "filters": len(self.filters),
            "test_helpers": len(self.test_helpers),
            "concerns": len(self.concerns),
            "scopes": len(self.scopes),
            "delegations": len(self.delegations),
            "total": self.total_count,
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "validations": [p.to_dict() for p in self.validations],
            "associations": [p.to_dict() for p in self.associations],
            "callbacks": [p.to_dict() for p in self.callbacks],
            "filters": [p.to_dict() for p in self.filters],
            "test_helpers": [p.to_dict() for p in self.test_helpers],
            "concerns": [p.to_dict() for p in self.concerns],
            "scopes": [p.to_dict() for p in self.scopes],
            "delegations": [p.to_dict() for p in self.delegations],
            "summary": self.summary,
        }


class RubyFrameworkPatternDetector:
    """
    Detector for Ruby framework patterns using Tree-sitter AST analysis.

    Identifies common patterns from Rails, RSpec, ActiveRecord, and other
    popular Ruby frameworks that act as decorators to configure behavior.
    """

    # Rails ActiveRecord validations
    VALIDATION_METHODS: Set[str] = {
        "validates",
        "validates_presence_of",
        "validates_absence_of",
        "validates_uniqueness_of",
        "validates_length_of",
        "validates_size_of",
        "validates_format_of",
        "validates_inclusion_of",
        "validates_exclusion_of",
        "validates_numericality_of",
        "validates_acceptance_of",
        "validates_confirmation_of",
        "validates_associated",
        "validate",  # Custom validation method
    }

    # Rails ActiveRecord associations
    ASSOCIATION_METHODS: Set[str] = {
        "has_many",
        "belongs_to",
        "has_one",
        "has_and_belongs_to_many",
        "has_one_attached",
        "has_many_attached",
        "has_rich_text",
    }

    # Rails ActiveRecord callbacks
    CALLBACK_METHODS: Set[str] = {
        "before_validation",
        "after_validation",
        "before_save",
        "after_save",
        "around_save",
        "before_create",
        "after_create",
        "around_create",
        "before_update",
        "after_update",
        "around_update",
        "before_destroy",
        "after_destroy",
        "around_destroy",
        "after_commit",
        "after_rollback",
        "after_initialize",
        "after_find",
        "after_touch",
    }

    # Rails controller filters
    FILTER_METHODS: Set[str] = {
        "before_action",
        "after_action",
        "around_action",
        "skip_before_action",
        "skip_after_action",
        "skip_around_action",
        "prepend_before_action",
        "append_before_action",
        "prepend_after_action",
        "append_after_action",
        "prepend_around_action",
        "append_around_action",
    }

    # RSpec test helpers
    RSPEC_METHODS: Set[str] = {
        "describe",
        "context",
        "let",
        "let!",
        "subject",
        "before",
        "after",
        "around",
        "shared_examples",
        "shared_context",
        "it_behaves_like",
    }

    # Rails concern patterns
    CONCERN_METHODS: Set[str] = {
        "include",
        "extend",
        "prepend",
        "class_methods",
    }

    # Rails scopes
    SCOPE_METHODS: Set[str] = {
        "scope",
        "default_scope",
    }

    # Rails delegations
    DELEGATION_METHODS: Set[str] = {
        "delegate",
        "delegate_missing_to",
    }

    def __init__(self, source_code: str):
        """
        Initialize the detector with source code.

        Args:
            source_code: Ruby source code to analyze
        """
        self.source_code = source_code
        self.source_lines = source_code.split('\n')

    def detect_all_patterns(self, ast_root: Node) -> FrameworkPatternsResult:
        """
        Detect all framework patterns in the AST.

        Args:
            ast_root: Root node of the Tree-sitter AST

        Returns:
            FrameworkPatternsResult with all detected patterns organized by type
        """
        result = FrameworkPatternsResult()

        # Detect all pattern types
        self._detect_validations(ast_root, result.validations)
        self._detect_associations(ast_root, result.associations)
        self._detect_callbacks(ast_root, result.callbacks)
        self._detect_filters(ast_root, result.filters)
        self._detect_rspec_patterns(ast_root, result.test_helpers)
        self._detect_concerns(ast_root, result.concerns)
        self._detect_scopes(ast_root, result.scopes)
        self._detect_delegations(ast_root, result.delegations)

        return result

    def _detect_validations(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails validation patterns."""
        for method in self.VALIDATION_METHODS:
            self._find_pattern_calls(node, method, "validation", patterns)

    def _detect_associations(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails association patterns."""
        for method in self.ASSOCIATION_METHODS:
            self._find_pattern_calls(node, method, "association", patterns)

    def _detect_callbacks(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails callback patterns."""
        for method in self.CALLBACK_METHODS:
            self._find_pattern_calls(node, method, "callback", patterns)

    def _detect_filters(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails controller filter patterns."""
        for method in self.FILTER_METHODS:
            self._find_pattern_calls(node, method, "filter", patterns)

    def _detect_rspec_patterns(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect RSpec test helper patterns."""
        for method in self.RSPEC_METHODS:
            self._find_pattern_calls(node, method, "test_helper", patterns)

    def _detect_concerns(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails concern patterns (include, extend, etc.)."""
        for method in self.CONCERN_METHODS:
            self._find_pattern_calls(node, method, "concern", patterns)

    def _detect_scopes(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails scope patterns."""
        for method in self.SCOPE_METHODS:
            self._find_pattern_calls(node, method, "scope", patterns)

    def _detect_delegations(self, node: Node, patterns: List[FrameworkPatternInfo]) -> None:
        """Detect Rails delegation patterns."""
        for method in self.DELEGATION_METHODS:
            self._find_pattern_calls(node, method, "delegation", patterns)

    def _find_pattern_calls(
        self,
        node: Node,
        method_name: str,
        pattern_type: str,
        patterns: List[FrameworkPatternInfo]
    ) -> None:
        """
        Recursively find all calls to a specific pattern method in the AST.

        Args:
            node: AST node to search from
            method_name: Name of the method to find
            pattern_type: Type of pattern (validation, association, etc.)
            patterns: List to append found patterns to
        """
        # Check if this is a call node
        if node.type == "call":
            # Look for identifier child matching method_name
            for child in node.children:
                if child.type == "identifier":
                    identifier_text = self.source_code[child.start_byte:child.end_byte]
                    if identifier_text == method_name:
                        # Found a match - extract arguments and create pattern info
                        arguments = self._extract_arguments(node)
                        pattern = FrameworkPatternInfo(
                            pattern_type=pattern_type,
                            method_name=method_name,
                            arguments=arguments,
                            line=node.start_point[0] + 1,  # Convert to 1-based
                            column=node.start_point[1],
                            context=self._get_context(node)
                        )
                        patterns.append(pattern)
                        break

        # Recursively search children
        for child in node.children:
            self._find_pattern_calls(child, method_name, pattern_type, patterns)

    def _extract_arguments(self, call_node: Node) -> List[str]:
        """
        Extract arguments from a method call node.

        Args:
            call_node: Call node to extract arguments from

        Returns:
            List of argument strings
        """
        arguments = []

        for child in call_node.children:
            if child.type == "argument_list":
                # Process all arguments in the list
                for arg_node in child.children:
                    arg_text = self._extract_argument_text(arg_node)
                    if arg_text:
                        arguments.append(arg_text)
            elif child.type == "do_block" or child.type == "block":
                # Indicate presence of a block
                arguments.append("{block}")

        return arguments

    def _extract_argument_text(self, arg_node: Node) -> Optional[str]:
        """
        Extract text from an argument node.

        Handles various argument types:
        - Symbols: :name
        - Strings: "name" or 'name'
        - Hashes: {key: value}
        - Arrays: [1, 2, 3]
        - Identifiers: variable_name

        Args:
            arg_node: Argument node to extract text from

        Returns:
            Argument text or None if not extractable
        """
        arg_type = arg_node.type

        # Skip structural tokens
        if arg_type in {",", "(", ")", "[", "]", "{", "}"}:
            return None

        # Extract symbol (most common in Rails patterns)
        if arg_type in {"simple_symbol", "delimited_symbol"}:
            text = self.source_code[arg_node.start_byte:arg_node.end_byte]
            return text

        # Extract string
        if arg_type in {"string", "string_content"}:
            text = self.source_code[arg_node.start_byte:arg_node.end_byte]
            return text

        # Extract hash - simplify to "{hash}"
        if arg_type == "hash":
            # Could parse hash pairs, but for now just indicate presence
            return "{hash}"

        # Extract array - simplify to "[array]"
        if arg_type == "array":
            return "[array]"

        # Extract identifier (variable name)
        if arg_type == "identifier":
            text = self.source_code[arg_node.start_byte:arg_node.end_byte]
            return text

        # Extract constant
        if arg_type == "constant":
            text = self.source_code[arg_node.start_byte:arg_node.end_byte]
            return text

        # Extract boolean/nil literals
        if arg_type in {"true", "false", "nil"}:
            return arg_type

        # Extract numeric literals
        if arg_type in {"integer", "float"}:
            text = self.source_code[arg_node.start_byte:arg_node.end_byte]
            return text

        # For other types, try to get the full text
        text = self.source_code[arg_node.start_byte:arg_node.end_byte].strip()
        if text and len(text) < 50:  # Avoid very long expressions
            return text

        return None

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
    def get_pattern_statistics(result: FrameworkPatternsResult) -> Dict[str, Any]:
        """
        Generate statistics about detected patterns.

        Args:
            result: FrameworkPatternsResult to analyze

        Returns:
            Dictionary with pattern statistics
        """
        stats: Dict[str, Any] = result.summary.copy()

        # Add pattern density metrics
        if result.total_count > 0:
            stats["most_common_type"] = max(
                result.summary.items(),
                key=lambda x: x[1] if x[0] != "total" else 0
            )[0] if result.total_count > 0 else None

            # Identify framework usage
            frameworks = []
            if result.validations or result.associations or result.callbacks:
                frameworks.append("Rails/ActiveRecord")
            if result.filters:
                frameworks.append("Rails/ActionController")
            if result.test_helpers:
                frameworks.append("RSpec")
            if result.scopes:
                frameworks.append("Rails/Scopes")

            stats["detected_frameworks"] = frameworks

        return stats
