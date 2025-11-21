"""
Duplication Metrics Extractor.

This module detects code duplication using a token-based approach with rolling
hash algorithm (Rabin-Karp). It identifies Type 1 (exact clones) and Type 2
(renamed clones with normalized identifiers) duplicates.

Code duplication increases maintenance cost, risk of bugs, and makes refactoring
harder. Identifying and reducing duplication is key to improving code quality
and maintainability.

Algorithm:
----------
1. **Tokenize**: Traverse AST and extract normalized tokens
   - Normalize identifiers to "ID" (detects renamed variables)
   - Normalize literals to "LIT"
   - Keep operators and keywords as-is

2. **Hash Sequences**: Use rolling window to hash token sequences
   - Window size: MIN_CLONE_TOKENS (30 tokens)
   - Hash each sequence and track positions

3. **Detect Clones**: Find sequences with 2+ occurrences
   - Each hash with multiple positions represents a duplicate

4. **Calculate Metrics**: Convert tokens to lines and compute ratios
   - Approximate 3 tokens per line
   - Calculate duplication ratio as percentage

Reference:
----------
Roy, C. K., & Cordy, J. R. (2007). A survey on software clone detection research.
Queen's School of Computing TR, 541(115), 64-68.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class DuplicationExtractor:
    """
    Extracts code duplication metrics using token-based clone detection.

    This extractor uses a rolling hash algorithm to detect duplicated code
    sequences. It normalizes identifiers and literals to detect Type 2 clones
    (structurally similar code with different variable names).

    Metrics calculated:
    - duplicated_lines: Estimated lines of duplicated code
    - duplication_ratio: Percentage of code that is duplicated (0-100)

    The MIN_CLONE_TOKENS threshold (30) is based on industry research by
    Roy & Cordy (2007), representing the minimum sequence length to consider
    as a meaningful clone.
    """

    name = "duplication"
    depends_on: List[str] = []

    # Industry standard minimum clone size
    # Updated from 30 (Roy & Cordy 2007, Java) to 50 (modern languages)
    # Aligns with jscpd (50) and approaches PMD/SonarQube (100)
    MIN_CLONE_TOKENS = 50

    # Tokens per line approximation for converting token counts to lines
    TOKENS_PER_LINE = 3

    # AST node types to skip during tokenization (prevent false positives)
    # These structural elements create false positives after normalization
    SKIP_NODE_TYPES = {
        # Import/require statements (all languages)
        "import_statement",
        "import_from_statement",
        "import_clause",
        "import_specifier",
        "namespace_import",
        "future_import_statement",  # Python: from __future__ import
        "require",  # Ruby
        "require_relative",  # Ruby
        "using_directive",  # C#
        "export_statement",  # JavaScript/TypeScript

        # Type definitions (create structural false positives)
        "type_alias_declaration",
        "interface_declaration",
        "type_annotation",
        "type_parameter_declaration",
        "generic_type",

        # Field/property declarations (data models)
        "field_declaration",
        "property_declaration",
        "class_variable_declaration",
        "property_signature",  # TypeScript interfaces

        # Enum definitions
        "enum_declaration",
        "enum_member",

        # Package/namespace declarations
        "package_declaration",
        "namespace_declaration",

        # Decorators (Python, TypeScript, Angular)
        "decorator",  # TypeScript @Component, @Injectable
        "decorated_definition",  # Python @property, @staticmethod, @dataclass

        # Attributes (C#)
        "attribute",  # [JsonProperty], [Serializable]
        "attribute_list",
        "attribute_declaration",

        # Events (C#)
        "event_declaration",  # public event EventHandler MyEvent
        "event_field_declaration",

        # JSX/TSX (React template code)
        "jsx_element",  # <div>...</div>
        "jsx_self_closing_element",  # <Component />
        "jsx_fragment",  # <>...</>
    }

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate duplication metrics from source code.

        Args:
            code: Source code string (not used - we analyze AST)
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: AST root node for analysis
            context: Optional context (not used)

        Returns:
            Dictionary containing:
            - duplicated_lines: Estimated number of duplicated lines
            - duplication_ratio: Percentage of code that is duplicated (0-100)

        Example:
            >>> extractor = DuplicationExtractor()
            >>> result = extractor.extract(code="", classes=[], functions=[], ast_root=root)
            >>> print(result['duplication_ratio'])
            15.5
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not ast_root:
            return {"duplicated_lines": 0, "duplication_ratio": 0.0}

        # Step 1: Tokenize the code
        tokens = self._tokenize_code(ast_root)

        # No duplication possible if code is too short
        if len(tokens) < self.MIN_CLONE_TOKENS:
            return {"duplicated_lines": 0, "duplication_ratio": 0.0}

        # Step 2: Detect duplicate sequences
        duplicates = self._detect_clones(tokens)

        # Step 3: Calculate metrics
        total_tokens = len(tokens)
        duplicated_tokens = self._count_duplicated_tokens(duplicates)

        # Convert tokens to lines (approximate)
        duplicated_lines = duplicated_tokens // self.TOKENS_PER_LINE

        # Calculate duplication ratio as percentage
        duplication_ratio = (
            (duplicated_tokens / total_tokens * 100) if total_tokens > 0 else 0.0
        )

        return {
            "duplicated_lines": duplicated_lines,
            "duplication_ratio": round(duplication_ratio, 2),
        }

    def _should_analyze_node(self, node: Any) -> bool:
        """
        Determine if AST node should be analyzed for duplication.

        Filters out structural code (imports, types, fields, decorators) and
        language-specific boilerplate that creates false positives after
        normalization. Only analyzes business logic.

        Args:
            node: AST node to check

        Returns:
            True if node should be analyzed, False to skip

        Example:
            >>> # Import statements return False
            >>> node = MockNode("import_statement")
            >>> self._should_analyze_node(node)
            False

            >>> # Python magic method returns False
            >>> node = MockNode("function_definition")  # with name="__init__"
            >>> self._should_analyze_node(node)
            False

            >>> # Business logic returns True
            >>> node = MockNode("if_statement")
            >>> self._should_analyze_node(node)
            True
        """
        if not node:
            return False

        # Universal filtering (language-agnostic)
        if node.type in self.SKIP_NODE_TYPES:
            return False

        # Language-specific filtering
        # Python: Filter magic methods (__init__, __eq__, etc.)
        if self._is_python_magic_method(node):
            return False

        # Ruby: Filter attr_accessor/reader/writer
        if self._is_ruby_attr_accessor(node):
            return False

        # Ruby: Filter module mixins (include/extend)
        if self._is_ruby_module_mixin(node):
            return False

        return True

    def _is_python_magic_method(self, node: Any) -> bool:
        """
        Check if node is a Python magic method (dunder method).

        Magic methods like __init__, __eq__, __str__ are boilerplate patterns
        with repetitive structure that should not be flagged as duplicates.

        Args:
            node: AST node to check

        Returns:
            True if node is a Python magic method, False otherwise

        Example:
            >>> # Function named __init__
            >>> node = parse_python("def __init__(self): pass")
            >>> self._is_python_magic_method(node)
            True

            >>> # Regular function
            >>> node = parse_python("def calculate(x): return x * 2")
            >>> self._is_python_magic_method(node)
            False
        """
        # Check if this is a Python function definition
        if node.type != "function_definition":
            return False

        # Look for identifier child with dunder name
        for child in node.children:
            if child.type == "identifier":
                try:
                    name = child.text.decode('utf-8') if isinstance(child.text, bytes) else child.text
                    # Check for double-underscore prefix and suffix
                    if name.startswith("__") and name.endswith("__") and len(name) > 4:
                        return True
                except (AttributeError, UnicodeDecodeError):
                    # If we can't read the name, assume it's not a magic method
                    pass

        return False

    def _is_ruby_attr_accessor(self, node: Any) -> bool:
        """
        Check if node is a Ruby attr_accessor/reader/writer call.

        These metaprogramming declarations create getter/setter methods and
        have repetitive structure that should not be flagged as duplicates.

        Args:
            node: AST node to check

        Returns:
            True if node is attr_accessor/reader/writer, False otherwise

        Example:
            >>> # Ruby attr_accessor
            >>> node = parse_ruby("attr_accessor :name, :age")
            >>> self._is_ruby_attr_accessor(node)
            True

            >>> # Regular method call
            >>> node = parse_ruby("validate_presence_of :name")
            >>> self._is_ruby_attr_accessor(node)
            False
        """
        # Check if this is a Ruby call node
        if node.type != "call":
            return False

        # Look for identifier child with attr_* name
        for child in node.children:
            if child.type == "identifier":
                try:
                    name = child.text.decode('utf-8') if isinstance(child.text, bytes) else child.text
                    if name in {"attr_accessor", "attr_reader", "attr_writer"}:
                        return True
                except (AttributeError, UnicodeDecodeError):
                    pass

        return False

    def _is_ruby_module_mixin(self, node: Any) -> bool:
        """
        Check if node is a Ruby include/extend statement.

        Module mixins are similar to import statements and should be filtered
        to avoid false positives from repeated module inclusions.

        Args:
            node: AST node to check

        Returns:
            True if node is include/extend, False otherwise

        Example:
            >>> # Ruby include
            >>> node = parse_ruby("include Serializable")
            >>> self._is_ruby_module_mixin(node)
            True

            >>> # Regular method call
            >>> node = parse_ruby("process_data")
            >>> self._is_ruby_module_mixin(node)
            False
        """
        # Check if this is a Ruby call node
        if node.type != "call":
            return False

        # Look for identifier child with include/extend name
        for child in node.children:
            if child.type == "identifier":
                try:
                    name = child.text.decode('utf-8') if isinstance(child.text, bytes) else child.text
                    if name in {"include", "extend", "prepend"}:  # prepend is also a mixin method
                        return True
                except (AttributeError, UnicodeDecodeError):
                    pass

        return False

    def _tokenize_code(self, root: Any) -> List[Tuple[str, str]]:
        """
        Traverse AST and extract normalized tokens.

        Normalization strategy:
        - Comments and whitespace: ignored
        - Identifiers: normalized to "ID"
        - Literals: normalized to "LIT"
        - Operators/keywords: kept as-is

        This allows detection of Type 2 clones (renamed variables).

        Args:
            root: AST root node

        Returns:
            List of (token_type, normalized_value) tuples
        """
        tokens: List[Tuple[str, str]] = []

        # Node types to ignore
        IGNORE_TYPES = {
            "comment",
            "line_comment",
            "block_comment",
            "single_line_comment",
            "multi_line_comment",
        }

        # Node types representing identifiers (variables, function names, etc.)
        IDENTIFIER_TYPES = {
            "identifier",
            "type_identifier",
            "field_identifier",
            "variable_name",
            "property_identifier",
        }

        # Node types representing literals
        LITERAL_TYPES = {
            "integer_literal",
            "float_literal",
            "string_literal",
            "boolean_literal",
            "character_literal",
            "null_literal",
            "number",
            "string",
            "true",
            "false",
            "null",
            "nil",
        }

        def traverse(node: Any) -> None:
            """Recursively traverse AST and collect tokens."""
            if not node:
                return

            # Skip structural nodes (imports, types, fields) - prevents false positives
            if not self._should_analyze_node(node):
                return

            node_type = node.type

            # Skip comments and whitespace
            if node_type in IGNORE_TYPES:
                return

            # Normalize identifiers to detect Type 2 clones
            if node_type in IDENTIFIER_TYPES:
                tokens.append(("ID", "ID"))
            # Normalize literals
            elif node_type in LITERAL_TYPES:
                tokens.append(("LIT", "LIT"))
            # Keep operators and keywords as-is
            else:
                tokens.append((node_type, node_type))

            # Traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return tokens

    def _detect_clones(
        self, tokens: List[Tuple[str, str]]
    ) -> List[List[int]]:
        """
        Use rolling hash to find duplicate sequences.

        Uses a sliding window approach with hash-based comparison:
        1. Slide window of MIN_CLONE_TOKENS over token sequence
        2. Compute hash of each window
        3. Track positions where each hash appears
        4. Return positions for hashes with 2+ occurrences

        Args:
            tokens: List of normalized tokens

        Returns:
            List of position lists, where each inner list contains
            the starting positions of a duplicated sequence
        """
        if len(tokens) < self.MIN_CLONE_TOKENS:
            return []

        hash_map: Dict[int, List[int]] = {}

        # Slide window over token sequence
        for i in range(len(tokens) - self.MIN_CLONE_TOKENS + 1):
            # Extract window of tokens
            window = tokens[i : i + self.MIN_CLONE_TOKENS]

            # Compute hash of token sequence
            # Using tuple() makes it hashable
            window_hash = hash(tuple(window))

            # Track position for this hash
            if window_hash in hash_map:
                hash_map[window_hash].append(i)
            else:
                hash_map[window_hash] = [i]

        # Return only sequences with 2+ occurrences (duplicates)
        duplicates = [
            positions for positions in hash_map.values() if len(positions) >= 2
        ]

        return duplicates

    def _count_duplicated_tokens(
        self, duplicates: List[List[int]]
    ) -> int:
        """
        Count total duplicated tokens, avoiding double-counting overlaps.

        Uses a set-based approach to mark which tokens are part of any
        duplicate sequence, then counts unique duplicated tokens.

        Args:
            duplicates: List of position lists for each duplicate sequence

        Returns:
            Total number of duplicated tokens
        """
        if not duplicates:
            return 0

        # Use a set to track which token positions are duplicated
        duplicated_positions: Set[int] = set()

        for positions in duplicates:
            # Mark all positions in each duplicate sequence
            for start_pos in positions:
                for offset in range(self.MIN_CLONE_TOKENS):
                    duplicated_positions.add(start_pos + offset)

        return len(duplicated_positions)
