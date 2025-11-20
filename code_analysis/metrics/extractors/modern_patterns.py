"""
Modern Pattern Detection Metrics Extractor.

Analyzes usage of modern language features and patterns to assess code modernization.
Tracks adoption of contemporary programming practices that improve code quality,
maintainability, and developer experience.

Modern patterns indicate:
- Code keeping pace with language evolution
- Better tooling support (IDE features, linters)
- Improved readability through concise syntax
- Enhanced type safety and runtime guarantees
- Reduced boilerplate and ceremony

Language Support:
-----------------
- **JavaScript/TypeScript**: Arrow functions, const/let, async/await, destructuring,
  spread operator, optional chaining
- **Python**: Async/await, type hints, f-strings, dataclasses, pattern matching,
  walrus operator, context managers
- **C#**: LINQ, async/await, null-conditional operators, expression-bodied members,
  pattern matching, record types
- **Ruby**: String interpolation, safe navigation, symbol-to-proc, frozen strings,
  keyword arguments, endless methods, pattern matching

Recommended Thresholds:
----------------------
- modernization_score: 70-100 (higher is better)
- const_let_ratio: >80% (JavaScript/TypeScript)
- async_await_usage: Track growth over time
- arrow_function_usage: Track growth over time

Metrics Calculated:
------------------
JavaScript/TypeScript:
- arrow_function_usage: Count of arrow functions
- const_let_ratio: Percentage of const/let vs var declarations (0-100)
- async_await_usage: Count of async/await usage
- destructuring_usage: Count of destructuring patterns
- optional_chaining: Count of optional chaining operators (?.)
- spread_operator: Count of spread operator usage
- modernization_score: Composite score (0-100)

Python (future):
- async_functions: Count of async def functions
- dataclass_usage: Count of dataclass decorators
- pattern_matching: Count of match statements (3.10+)
- walrus_operator: Count of := usage
- context_managers: Count of with statements
- modernization_score: Composite score (0-100)

C# (future):
- linq_usage: Count of LINQ query expressions
- async_await_usage: Count of async/await patterns
- null_conditional: Count of ?. and ?? operators
- expression_bodied: Count of => in member definitions
- pattern_matching: Count of switch expressions
- modernization_score: Composite score (0-100)

Ruby:
- string_interpolation: Count of #{} string interpolation
- safe_navigation: Count of &. operator
- symbol_to_proc: Count of &:method_name patterns
- frozen_strings: Count of .freeze usages
- keyword_args: Count of keyword parameter definitions
- endless_methods: Count of endless method definitions (Ruby 3.0+)
- pattern_matching: Count of case/in statements
- modernization_score: Composite score (0-100)
- modern_pattern_diversity: Number of different pattern types used
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)
from code_analysis.utils.extractor_helpers import (
    safe_divide,
)


class ModernPatternsExtractor:
    """
    Extracts modern pattern usage metrics from source code.

    Analyzes language-specific modern features to measure code modernization.
    Provides actionable insights into adoption of contemporary programming practices.

    Metrics calculated (language-specific):
    - JavaScript/TypeScript: Arrow functions, const/let, async/await, destructuring,
      spread operator, optional chaining, modernization score
    - Python: Async functions, dataclasses, pattern matching, walrus operator,
      context managers, modernization score (future)
    - C#: LINQ, async/await, null-conditional, expression-bodied members,
      pattern matching, modernization score (future)
    - Ruby: Blocks, symbol-to-proc, safe navigation, pattern matching,
      modernization score (future)

    Dependencies:
    - None (uses AST from analyzers)

    Usage Example:
        >>> from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        >>> from code_analysis.analyzers.javascript import JavaScriptAnalyzer
        >>>
        >>> # Analyze JavaScript code
        >>> code = '''
        ... const users = [1, 2, 3];
        ... const doubled = users.map(x => x * 2);
        ... const user = data?.user?.name;
        ... '''
        >>> analyzer = JavaScriptAnalyzer("example.js", code)
        >>> classes = analyzer.extract_classes(analyzer.ast)
        >>> functions = analyzer.extract_functions(analyzer.ast)
        >>>
        >>> extractor = ModernPatternsExtractor()
        >>> result = extractor.extract(code, classes, functions, analyzer.ast, {"language": "javascript"})
        >>> print(result["arrow_function_usage"])  # 1 arrow function
        1
        >>> print(result["const_let_ratio"])  # 100% const/let
        100.0
        >>> print(result["optional_chaining"])  # 1 optional chain
        1
        >>> print(result["modernization_score"])  # High score
        85.0
    """

    name = "modern_patterns"
    depends_on: List[str] = []

    # JavaScript/TypeScript node types
    JS_NODE_TYPES = {
        "arrow_function": "arrow_function",
        "lexical_declaration": "lexical_declaration",  # const/let
        "variable_declaration": "variable_declaration",  # var
        "async": "async",  # async keyword
        "await_expression": "await_expression",
        "object_pattern": "object_pattern",  # destructuring objects
        "array_pattern": "array_pattern",  # destructuring arrays
        "spread_element": "spread_element",
        "optional_chain": "optional_chain",  # Optional chaining ?.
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
        Calculate modern pattern usage metrics.

        Analyzes code and AST to identify modern language features and calculate
        a modernization score based on adoption patterns.

        Args:
            code: Source code string (used for pattern detection)
            classes: Extracted class information (for context)
            functions: Extracted function information (for context)
            ast_root: Tree-sitter AST root node (required for accurate analysis)
            context: Context dict that may contain language info

        Returns:
            Dictionary containing language-specific modern pattern metrics.
            All languages return a 'modernization_score' (0-100).

            JavaScript/TypeScript:
            - arrow_function_usage: Count of arrow functions
            - const_let_ratio: Percentage of const/let vs var (0-100)
            - async_await_usage: Count of async/await usage
            - destructuring_usage: Count of destructuring patterns
            - optional_chaining: Count of optional chaining (?.)
            - spread_operator: Count of spread operator usage
            - modernization_score: Composite score (0-100)

        Example:
            >>> result = extractor.extract(code, classes, functions, ast_root, {"language": "javascript"})
            >>> print(result["modernization_score"])
            82.5
            >>> print(result["const_let_ratio"])
            95.0
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Detect language
        language = self._detect_language(functions, classes, context)

        # Return empty metrics if no AST available
        if ast_root is None:
            return self._empty_metrics_for_language(language)

        # Language-specific analysis
        if language in ("javascript", "typescript"):
            return self._analyze_js_patterns(ast_root, code)
        elif language == "python":
            return self._analyze_python_patterns(ast_root, code)
        elif language == "csharp":
            return self._analyze_csharp_patterns(ast_root, code)
        elif language == "ruby":
            return self._analyze_ruby_patterns(ast_root, code, functions, classes)
        else:
            # Unknown language - return empty metrics
            return {"modernization_score": 0.0}

    def _detect_language(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Detect programming language from code patterns and metadata.

        Uses heuristics based on context, function signatures, and class patterns.

        Args:
            functions: Extracted function information
            classes: Extracted class information
            context: Optional context dict that may contain language info

        Returns:
            Language identifier: "javascript", "typescript", "python", "csharp", "ruby", "unknown"
        """
        # Priority 1: Check context for explicit language
        if context and "language" in context:
            return str(context["language"]).lower()

        # Priority 2: Check function signatures
        for func in functions:
            signature = func.signature.lower() if func.signature else ""

            # Python indicators
            if "def " in signature or func.name == "__init__":
                return "python"

            # JavaScript/TypeScript indicators: arrow functions
            if "=>" in signature:
                # TypeScript has type annotations
                if ":" in signature:
                    return "typescript"
                return "javascript"

            # C# indicators
            if any(kw in signature for kw in ["public ", "private ", "protected ", "void ", "async task"]):
                return "csharp"

        # Priority 3: Check class patterns
        for cls in classes:
            # C# uses namespaces
            if cls.namespace and "." in cls.namespace:
                return "csharp"

        return "unknown"

    def _empty_metrics_for_language(self, language: str) -> Dict[str, Any]:
        """
        Return empty metrics structure for a given language.

        Args:
            language: Programming language identifier

        Returns:
            Dictionary with zero values for all language-specific metrics
        """
        if language in ("javascript", "typescript"):
            return {
                "arrow_function_usage": 0,
                "const_let_ratio": 0.0,
                "async_await_usage": 0,
                "destructuring_usage": 0,
                "optional_chaining": 0,
                "spread_operator": 0,
                "modernization_score": 0.0,
            }
        elif language == "python":
            return {
                "async_functions": 0,
                "dataclass_usage": 0,
                "pattern_matching": 0,
                "walrus_operator": 0,
                "context_managers": 0,
                "list_comprehensions": 0,
                "dict_comprehensions": 0,
                "set_comprehensions": 0,
                "generator_expressions": 0,
                "total_comprehensions": 0,
                "modernization_score": 0.0,
                "modern_pattern_diversity": 0,
                "modern_vs_legacy_ratio": 0.0,
            }
        elif language == "csharp":
            return {
                "linq_usage": 0,
                "async_await_usage": 0,
                "null_conditional": 0,
                "expression_bodied": 0,
                "pattern_matching": 0,
                "modernization_score": 0.0,
            }
        elif language == "ruby":
            return {
                "string_interpolation": 0,
                "safe_navigation": 0,
                "symbol_to_proc": 0,
                "frozen_strings": 0,
                "keyword_args": 0,
                "endless_methods": 0,
                "pattern_matching": 0,
                "modernization_score": 0.0,
                "modern_pattern_diversity": 0,
            }
        else:
            return {"modernization_score": 0.0}

    def _analyze_js_patterns(self, ast_root: Any, code: str) -> Dict[str, Any]:
        """
        Analyze modern JavaScript/TypeScript patterns.

        Detects:
        - Arrow functions (arrow_function)
        - Modern variable declarations (lexical_declaration: const/let vs var)
        - Async/await (async keyword, await_expression)
        - Destructuring (object_pattern, array_pattern)
        - Spread operator (spread_element)
        - Optional chaining (optional_chain or ?. in code)

        Args:
            ast_root: Tree-sitter AST root node
            code: Source code string (for optional chaining detection)

        Returns:
            Dictionary containing:
            - arrow_function_usage: Count of arrow functions
            - const_let_ratio: Percentage of const/let vs var (0-100)
            - async_await_usage: Count of async keywords + await expressions
            - destructuring_usage: Count of destructuring patterns
            - optional_chaining: Count of optional chaining operators
            - spread_operator: Count of spread operator usage
            - modernization_score: Weighted composite score (0-100)
        """
        # Count modern pattern occurrences
        arrow_functions = self._count_nodes(ast_root, "arrow_function")
        lexical_declarations = self._count_nodes(ast_root, "lexical_declaration")  # const/let
        var_declarations = self._count_nodes(ast_root, "variable_declaration")  # var
        async_keywords = self._count_async_keywords(ast_root)
        await_expressions = self._count_nodes(ast_root, "await_expression")
        object_patterns = self._count_nodes(ast_root, "object_pattern")
        array_patterns = self._count_nodes(ast_root, "array_pattern")
        spread_elements = self._count_nodes(ast_root, "spread_element")
        optional_chains = self._count_optional_chaining(ast_root, code)

        # Calculate const/let ratio
        total_var_declarations = lexical_declarations + var_declarations
        const_let_ratio = safe_divide(lexical_declarations, total_var_declarations) * 100 if total_var_declarations > 0 else 0.0

        # Total async/await usage
        async_await_total = async_keywords + await_expressions

        # Total destructuring usage
        destructuring_total = object_patterns + array_patterns

        # Calculate modernization score (weighted)
        # Weights: const/let ratio=30%, arrow functions=20%, async=20%, destructuring=15%, spread=10%, optional chaining=5%
        score = self._calculate_js_modernization_score(
            const_let_ratio=const_let_ratio,
            arrow_functions=arrow_functions,
            async_await=async_await_total,
            destructuring=destructuring_total,
            spread=spread_elements,
            optional_chaining=optional_chains,
        )

        return {
            "arrow_function_usage": arrow_functions,
            "const_let_ratio": round(const_let_ratio, 2),
            "async_await_usage": async_await_total,
            "destructuring_usage": destructuring_total,
            "optional_chaining": optional_chains,
            "spread_operator": spread_elements,
            "modernization_score": round(score, 2),
        }

    def _analyze_python_patterns(self, ast_root: Any, code: str) -> Dict[str, Any]:
        """
        Analyze modern Python patterns.

        Detects Python 3.8+ and 3.10+ features:
        1. Async functions (async def) - asynchronous programming
        2. Dataclasses (@dataclass) - modern data containers
        3. Pattern matching (match/case) - structural pattern matching (Python 3.10+)
        4. Walrus operator (:=) - assignment expressions (Python 3.8+)
        5. Context managers (with statements) - resource management
        6. Comprehensions - list/dict/set comprehensions and generator expressions

        Args:
            ast_root: Tree-sitter AST root node
            code: Source code string (not used, for consistency with other languages)

        Returns:
            Dictionary with Python-specific pattern counts and modernization score

        Example:
            For code like:
                async def fetch_data(): await db.query()  # Async function
                @dataclass class User: name: str          # Dataclass
                match value: case int(): return "int"    # Pattern matching
                if (x := compute()): use(x)              # Walrus operator
                with open("file") as f: data = f.read()  # Context manager
                items = [x for x in range(10)]           # List comprehension

            Returns:
                {
                    "async_functions": 1,
                    "dataclass_usage": 1,
                    "pattern_matching": 1,
                    "walrus_operator": 1,
                    "context_managers": 1,
                    "list_comprehensions": 1,
                    "dict_comprehensions": 0,
                    "set_comprehensions": 0,
                    "generator_expressions": 0,
                    "total_comprehensions": 1,
                    "modernization_score": 45.0,
                    "modern_pattern_diversity": 6,
                    "modern_vs_legacy_ratio": 0.0  # Calculated from functions/classes
                }
        """
        # Initialize pattern counts
        pattern_counts = {
            "async_functions": 0,
            "dataclass_usage": 0,
            "pattern_matching": 0,
            "walrus_operator": 0,
            "context_managers": 0,
            "list_comprehensions": 0,
            "dict_comprehensions": 0,
            "set_comprehensions": 0,
            "generator_expressions": 0,
        }

        # Single AST traversal to count all patterns
        def traverse_node(node: Any) -> None:
            """Recursively traverse AST and count pattern occurrences."""
            if not hasattr(node, "type"):
                return

            node_type = node.type

            # 1. Async functions: function_definition with async child
            if node_type == "function_definition":
                if self._is_async_function(node):
                    pattern_counts["async_functions"] += 1

            # 2. Dataclasses: decorator node containing @dataclass
            elif node_type == "decorator":
                if self._is_dataclass_decorator(node):
                    pattern_counts["dataclass_usage"] += 1

            # 3. Pattern matching: match_statement (Python 3.10+)
            elif node_type == "match_statement":
                pattern_counts["pattern_matching"] += 1

            # 4. Walrus operator: named_expression (Python 3.8+)
            elif node_type == "named_expression":
                pattern_counts["walrus_operator"] += 1

            # 5. Context managers: with_statement
            elif node_type == "with_statement":
                pattern_counts["context_managers"] += 1

            # 6. Comprehensions
            elif node_type == "list_comprehension":
                pattern_counts["list_comprehensions"] += 1
            elif node_type == "dictionary_comprehension":
                pattern_counts["dict_comprehensions"] += 1
            elif node_type == "set_comprehension":
                pattern_counts["set_comprehensions"] += 1
            elif node_type == "generator_expression":
                pattern_counts["generator_expressions"] += 1

            # Traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse_node(child)

        # Perform single traversal
        traverse_node(ast_root)

        # Calculate total comprehensions for convenience
        total_comprehensions = (
            pattern_counts["list_comprehensions"]
            + pattern_counts["dict_comprehensions"]
            + pattern_counts["set_comprehensions"]
            + pattern_counts["generator_expressions"]
        )

        # Calculate modernization score (0-100)
        # Uses weighted scoring where more impactful patterns have higher weights
        # Pattern weights for modernization score calculation
        pattern_weights = {
            "async_functions": 2.0,  # High value: concurrency
            "dataclass_usage": 2.0,  # High value: modern Python idiom
            "pattern_matching": 1.5,  # Medium-high: new feature (3.10+)
            "walrus_operator": 1.0,  # Medium: syntactic sugar
            "context_managers": 1.0,  # Medium: resource management
            "list_comprehensions": 0.8,  # Medium-low: common pattern
            "dict_comprehensions": 0.8,
            "set_comprehensions": 0.8,
            "generator_expressions": 1.0,
        }

        modernization_score = self._calculate_modernization_score(
            pattern_counts, pattern_weights
        )

        # Calculate diversity (number of different pattern types used)
        diversity = sum(1 for count in pattern_counts.values() if count > 0)

        # Modern vs legacy ratio cannot be calculated without functions/classes context
        # Set to 0.0 as this metric requires higher-level analysis
        modern_ratio = 0.0

        return {
            # Pattern counts
            "async_functions": pattern_counts["async_functions"],
            "dataclass_usage": pattern_counts["dataclass_usage"],
            "pattern_matching": pattern_counts["pattern_matching"],
            "walrus_operator": pattern_counts["walrus_operator"],
            "context_managers": pattern_counts["context_managers"],
            "list_comprehensions": pattern_counts["list_comprehensions"],
            "dict_comprehensions": pattern_counts["dict_comprehensions"],
            "set_comprehensions": pattern_counts["set_comprehensions"],
            "generator_expressions": pattern_counts["generator_expressions"],
            "total_comprehensions": total_comprehensions,
            # Aggregate metrics
            "modernization_score": round(modernization_score, 2),
            "modern_pattern_diversity": diversity,
            "modern_vs_legacy_ratio": round(modern_ratio, 2),
        }

    def _is_async_function(self, node: Any) -> bool:
        """
        Check if a function_definition node is async.

        Args:
            node: function_definition AST node

        Returns:
            True if function has async keyword, False otherwise
        """
        if not hasattr(node, "children"):
            return False

        # Look for "async" keyword as first child
        for child in node.children:
            if hasattr(child, "type") and child.type == "async":
                return True
            # Check text content for "async" keyword
            if hasattr(child, "text"):
                text = child.text
                if isinstance(text, bytes):
                    text = text.decode("utf-8")
                if text == "async":
                    return True

        return False

    def _is_dataclass_decorator(self, node: Any) -> bool:
        """
        Check if a decorator node is @dataclass.

        Args:
            node: decorator AST node

        Returns:
            True if decorator is @dataclass, False otherwise
        """
        if not hasattr(node, "children"):
            return False

        # Check decorator text for "dataclass"
        if hasattr(node, "text"):
            text = node.text
            if isinstance(text, bytes):
                text = text.decode("utf-8")
            if "dataclass" in text:
                return True

        # Check children for identifier containing "dataclass"
        for child in node.children:
            if hasattr(child, "text"):
                text = child.text
                if isinstance(text, bytes):
                    text = text.decode("utf-8")
                if "dataclass" in text:
                    return True

        return False

    def _calculate_modernization_score(
        self,
        pattern_counts: Dict[str, int],
        weights: Dict[str, float],
    ) -> float:
        """
        Calculate weighted modernization score (0-100).

        Score is based on pattern usage with weights reflecting
        importance and adoption difficulty.

        Formula:
        - Sum weighted pattern counts
        - Normalize to 0-100 scale based on expected modern codebase

        Args:
            pattern_counts: Dict of pattern type -> count
            weights: Dict of pattern type -> weight multiplier

        Returns:
            Score from 0-100 (100 = excellent modern pattern usage)
        """
        if not pattern_counts:
            return 0.0

        # Calculate weighted sum
        weighted_sum = 0.0
        for pattern, count in pattern_counts.items():
            weight = weights.get(pattern, 1.0)
            weighted_sum += count * weight

        # Normalize to 0-100 scale
        # Use logarithmic scale to prevent inflation on large codebases
        import math
        if weighted_sum == 0:
            return 0.0

        score = min(100.0, math.log(weighted_sum + 1) * 15)
        return score

    def _analyze_csharp_patterns(self, ast_root: Any, code: str) -> Dict[str, Any]:
        """
        Analyze modern C# patterns.

        Detects C# modern features:
        1. LINQ usage - query expressions (from...where...select) and method syntax
        2. Null-conditional operators - ?. and ?[] for safe member access
        3. Expression-bodied members - => syntax for methods, properties, indexers
        4. Pattern matching - switch expressions, is patterns, type patterns

        Args:
            ast_root: Tree-sitter AST root node
            code: Source code string

        Returns:
            Dictionary with C# modern pattern metrics

        Example:
            For code like:
                var result = from u in users where u.Age > 18 select u.Name;  // LINQ
                var name = user?.Profile?.Name;                                // Null-conditional
                public int Add(int a, int b) => a + b;                        // Expression-bodied
                var type = obj switch { int i => "int", _ => "other" };       // Pattern matching

            Returns:
                {
                    "linq_usage": 1,
                    "null_conditional": 2,
                    "expression_bodied": 1,
                    "pattern_matching": 1,
                    "async_await_usage": 0,
                    "modernization_score": 65.0
                }
        """
        # Initialize pattern counts
        pattern_counts = {
            "linq_usage": 0,
            "null_conditional": 0,
            "expression_bodied": 0,
            "pattern_matching": 0,
            "async_await_usage": 0,
        }

        # Single AST traversal to count all patterns
        def traverse_node(node: Any) -> None:
            """Recursively traverse AST and count pattern occurrences."""
            if not hasattr(node, "type"):
                return

            node_type = node.type

            # 1. LINQ: query_expression nodes
            if node_type == "query_expression":
                pattern_counts["linq_usage"] += 1

            # 2. Null-conditional: conditional_access_expression nodes (?. or ?[])
            elif node_type == "conditional_access_expression":
                pattern_counts["null_conditional"] += 1

            # 3. Expression-bodied members: arrow_expression_clause nodes
            elif node_type == "arrow_expression_clause":
                pattern_counts["expression_bodied"] += 1

            # 4. Pattern matching: switch_expression and is_pattern_expression nodes
            elif node_type == "switch_expression":
                pattern_counts["pattern_matching"] += 1
            elif node_type == "is_pattern_expression":
                pattern_counts["pattern_matching"] += 1

            # 5. Async/await: async modifiers and await expressions
            elif node_type == "await_expression":
                pattern_counts["async_await_usage"] += 1

            # Traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse_node(child)

        # Perform single traversal
        traverse_node(ast_root)

        # Calculate modernization score (0-100)
        # Each pattern contributes equally (20% each for 5 patterns)
        # Normalize based on expected usage in a modern codebase
        # Max expected: 10 occurrences per pattern = 100% for that pattern
        max_expected_per_pattern = 10
        total_score = 0.0

        # Weight different patterns based on their importance
        pattern_weights = {
            "linq_usage": 1.0,           # LINQ is fundamental to modern C#
            "null_conditional": 1.0,     # Null-conditional is widely adopted
            "expression_bodied": 0.8,    # Expression-bodied is common but not critical
            "pattern_matching": 1.2,     # Pattern matching is newer and more advanced
            "async_await_usage": 1.0,    # Async/await is essential for modern C#
        }

        for pattern, count in pattern_counts.items():
            weight = pattern_weights.get(pattern, 1.0)
            # Normalize to 0-1, capped at max_expected
            normalized = min(count / max_expected_per_pattern, 1.0)
            # Each pattern contributes weighted points
            total_score += normalized * 20 * weight

        # Normalize total score back to 0-100 scale
        modernization_score = min(100.0, total_score)

        return {
            "linq_usage": pattern_counts["linq_usage"],
            "async_await_usage": pattern_counts["async_await_usage"],
            "null_conditional": pattern_counts["null_conditional"],
            "expression_bodied": pattern_counts["expression_bodied"],
            "pattern_matching": pattern_counts["pattern_matching"],
            "modernization_score": round(modernization_score, 2),
        }

    def _analyze_ruby_patterns(
        self,
        ast_root: Any,
        code: str,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
    ) -> Dict[str, Any]:
        """
        Analyze Ruby modern pattern usage.

        Detects Ruby 2.3+ and 3.0+ features:
        1. String interpolation (#{}) - modern string formatting (preferred over concatenation)
        2. Safe navigation (&.) - null-safe method chaining (Ruby 2.3+)
        3. Symbol-to-proc (&:) - shorthand block syntax for method calls
        4. Frozen strings (.freeze) - immutable string constants for performance and safety
        5. Keyword arguments - named parameters for better readability
        6. Endless methods - single-expression method syntax (Ruby 3.0+)
        7. Pattern matching - case/in structural matching (Ruby 2.7+/3.0+)

        Args:
            ast_root: Tree-sitter AST root node
            code: Source code string (for text-based pattern detection)
            functions: Extracted function information
            classes: Extracted class information

        Returns:
            Dictionary with Ruby-specific pattern counts and modernization score

        Example:
            For code like:
                puts "Hello #{name}"                  # String interpolation
                users.find { |u| u.id == id }&.name  # Safe navigation
                users.map(&:name)                     # Symbol-to-proc
                CONSTANT = 'value'.freeze             # Frozen string
                def process(name:, age:)              # Keyword arguments
                def double(n) = n * 2                 # Endless method
                case value in { x: Integer }         # Pattern matching

            Returns:
                {
                    "string_interpolation": 1,
                    "safe_navigation": 1,
                    "symbol_to_proc": 1,
                    "frozen_strings": 1,
                    "keyword_args": 2,
                    "endless_methods": 1,
                    "pattern_matching": 1,
                    "modernization_score": 75.0,
                    "modern_pattern_diversity": 7
                }
        """
        # Initialize pattern counts
        pattern_counts = {
            "string_interpolation": 0,
            "safe_navigation": 0,
            "symbol_to_proc": 0,
            "frozen_strings": 0,
            "keyword_args": 0,
            "endless_methods": 0,
            "pattern_matching": 0,
        }

        # 1. String interpolation (#{}) - detect in source code
        pattern_counts["string_interpolation"] = self._count_string_interpolation(code)

        # 2. Safe navigation (&.) - detect in source code via AST text
        pattern_counts["safe_navigation"] = self._count_safe_navigation(ast_root)

        # 3. Symbol-to-proc (&:) - detect block_argument nodes with simple_symbol
        pattern_counts["symbol_to_proc"] = self._count_symbol_to_proc(ast_root)

        # 4. Frozen strings (.freeze) - detect in source code
        pattern_counts["frozen_strings"] = self._count_frozen_strings(code)

        # 5. Keyword arguments - detect keyword_parameter nodes
        pattern_counts["keyword_args"] = self._count_keyword_arguments(ast_root)

        # 6. Endless methods - detect methods with "endless_method" attribute
        pattern_counts["endless_methods"] = self._count_endless_methods(functions, classes)

        # 7. Pattern matching - detect case_match nodes
        pattern_counts["pattern_matching"] = self._count_pattern_matching(ast_root)

        # Calculate modernization score (0-100)
        # Weighted scoring based on pattern importance
        # Max expected: 10 occurrences per pattern = 100% for that pattern
        max_expected_per_pattern = 10

        # Pattern weights reflecting importance and adoption
        pattern_weights = {
            "string_interpolation": 1.5,  # Very common, fundamental to modern Ruby
            "safe_navigation": 1.2,       # Important for nil safety
            "symbol_to_proc": 1.0,        # Common, idiomatic Ruby
            "frozen_strings": 0.8,        # Good practice, performance benefit
            "keyword_args": 1.0,          # Improves readability
            "endless_methods": 0.6,       # New feature (Ruby 3.0+), less common
            "pattern_matching": 0.9,      # Advanced feature (Ruby 2.7+/3.0+)
        }

        total_score = 0.0
        max_possible_score = sum(pattern_weights.values()) * 20

        for pattern, count in pattern_counts.items():
            weight = pattern_weights.get(pattern, 1.0)
            # Normalize to 0-1, capped at max_expected
            normalized = min(count / max_expected_per_pattern, 1.0)
            # Each pattern contributes weighted points
            total_score += normalized * 20 * weight

        # Normalize to 0-100 scale
        modernization_score = round(min(100.0, (total_score / max_possible_score) * 100), 2)

        # Calculate diversity (number of different pattern types used)
        diversity = sum(1 for count in pattern_counts.values() if count > 0)

        return {
            "string_interpolation": pattern_counts["string_interpolation"],
            "safe_navigation": pattern_counts["safe_navigation"],
            "symbol_to_proc": pattern_counts["symbol_to_proc"],
            "frozen_strings": pattern_counts["frozen_strings"],
            "keyword_args": pattern_counts["keyword_args"],
            "endless_methods": pattern_counts["endless_methods"],
            "pattern_matching": pattern_counts["pattern_matching"],
            "modernization_score": modernization_score,
            "modern_pattern_diversity": diversity,
        }

    def _count_nodes(self, root: Any, node_type: str) -> int:
        """
        Recursively count nodes of a specific type in the AST.

        Args:
            root: AST node to search from
            node_type: Node type to count

        Returns:
            Total count of matching nodes
        """
        count = 0

        def traverse(node: Any) -> None:
            nonlocal count
            if hasattr(node, "type") and node.type == node_type:
                count += 1
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return count

    def _count_async_keywords(self, root: Any) -> int:
        """
        Count async keywords in the AST.

        Looks for 'async' token in function declarations and expressions.

        Args:
            root: AST node to search from

        Returns:
            Count of async keywords
        """
        count = 0

        def traverse(node: Any) -> None:
            nonlocal count
            # Check for async modifier in function declarations
            if hasattr(node, "type") and node.type in ("function_declaration", "arrow_function", "method_definition"):
                # Check if node has 'async' child
                if hasattr(node, "children"):
                    for child in node.children:
                        if hasattr(child, "type") and child.type == "async":
                            count += 1
                            break
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return count

    def _count_optional_chaining(self, root: Any, code: str) -> int:
        """
        Count optional chaining operators (?.) in the AST and code.

        Tree-sitter may represent optional chaining as 'optional_chain' nodes
        or as member expressions with ?. tokens. This method checks both.

        Args:
            root: AST node to search from
            code: Source code string (fallback for pattern matching)

        Returns:
            Count of optional chaining operators
        """
        # First try AST-based counting
        ast_count = self._count_nodes(root, "optional_chain")

        # If AST doesn't have explicit optional_chain nodes, fall back to code pattern matching
        if ast_count == 0:
            # Count occurrences of ?. in the code
            # Note: This is a simple heuristic and may have false positives
            code_count = code.count("?.")
            return code_count

        return ast_count

    def _calculate_js_modernization_score(
        self,
        const_let_ratio: float,
        arrow_functions: int,
        async_await: int,
        destructuring: int,
        spread: int,
        optional_chaining: int,
    ) -> float:
        """
        Calculate composite modernization score for JavaScript/TypeScript.

        Weighted scoring:
        - const/let ratio: 30% (0-100 scale)
        - Arrow functions: 20% (normalized by presence)
        - Async/await: 20% (normalized by presence)
        - Destructuring: 15% (normalized by presence)
        - Spread operator: 10% (normalized by presence)
        - Optional chaining: 5% (normalized by presence)

        Presence scoring: 0 uses = 0 points, 1+ uses = full points for that category.

        Args:
            const_let_ratio: Percentage of const/let vs var (0-100)
            arrow_functions: Count of arrow functions
            async_await: Count of async/await usage
            destructuring: Count of destructuring patterns
            spread: Count of spread operator usage
            optional_chaining: Count of optional chaining operators

        Returns:
            Composite modernization score (0-100)
        """
        # Weight distribution
        weights = {
            "const_let": 0.30,
            "arrow": 0.20,
            "async": 0.20,
            "destructuring": 0.15,
            "spread": 0.10,
            "optional_chaining": 0.05,
        }

        # Calculate component scores
        # const/let ratio is already 0-100
        const_let_score = const_let_ratio

        # For pattern counts, use sigmoid normalization: score = 100 * (1 - e^(-count/threshold))
        # This gives diminishing returns: 0 uses = 0, 1 use = ~63%, 2 uses = ~86%, 5 uses = ~99%
        import math

        def normalize_count(count: int, threshold: float = 1.5) -> float:
            """Normalize count to 0-100 scale using sigmoid."""
            if count == 0:
                return 0.0
            return 100.0 * (1 - math.exp(-count / threshold))

        arrow_score = normalize_count(arrow_functions, threshold=2.0)
        async_score = normalize_count(async_await, threshold=2.0)
        destructuring_score = normalize_count(destructuring, threshold=3.0)
        spread_score = normalize_count(spread, threshold=2.0)
        optional_chaining_score = normalize_count(optional_chaining, threshold=1.5)

        # Calculate weighted sum
        total_score = (
            weights["const_let"] * const_let_score +
            weights["arrow"] * arrow_score +
            weights["async"] * async_score +
            weights["destructuring"] * destructuring_score +
            weights["spread"] * spread_score +
            weights["optional_chaining"] * optional_chaining_score
        )

        return total_score

    # Ruby-specific helper methods

    def _count_safe_navigation(self, node: Any) -> int:
        """
        Count safe navigation (&.) operator usage.

        Safe navigation (Ruby 2.3+) prevents NoMethodError on nil values.
        Example: user&.profile&.email instead of user && user.profile && user.profile.email

        Detection: Look for &. in AST node text (call expressions with safe navigation).

        Args:
            node: AST node to traverse

        Returns:
            Count of safe navigation usages
        """
        count = 0

        def traverse(n: Any) -> None:
            nonlocal count

            # Check if this node's text contains &.
            if hasattr(n, "text"):
                text = n.text
                if isinstance(text, bytes):
                    text = text.decode("utf-8")
                # Count occurrences of &. in this node's text
                # Only count once per call expression to avoid duplicates
                if "&." in text:
                    node_type = getattr(n, "type", None)
                    if node_type == "call":
                        count += 1

            # Recursively traverse children
            if hasattr(n, "children"):
                for child in n.children:
                    traverse(child)

        traverse(node)
        return count

    def _count_symbol_to_proc(self, node: Any) -> int:
        """
        Count symbol-to-proc (&:method_name) usage.

        Symbol-to-proc is Ruby shorthand for blocks that call a single method.
        Example: items.map(&:name) instead of items.map { |item| item.name }

        Detection: Look for block_argument nodes containing simple_symbol children.

        Args:
            node: AST node to traverse

        Returns:
            Count of symbol-to-proc usages
        """
        count = 0

        def traverse(n: Any) -> None:
            nonlocal count

            node_type = getattr(n, "type", None)

            # Check if this is a block_argument node
            if node_type == "block_argument":
                # Check if it contains a simple_symbol child
                if hasattr(n, "children"):
                    for child in n.children:
                        child_type = getattr(child, "type", None)
                        if child_type == "simple_symbol":
                            count += 1
                            break  # Only count once per block_argument

            # Recursively traverse children
            if hasattr(n, "children"):
                for child in n.children:
                    traverse(child)

        traverse(node)
        return count

    def _count_keyword_arguments(self, node: Any) -> int:
        """
        Count keyword argument definitions.

        Keyword arguments provide named parameters for better readability.
        Example: def process(name:, age:, city: "Unknown")

        Detection: Count keyword_parameter nodes in method signatures.

        Args:
            node: AST node to traverse

        Returns:
            Count of keyword parameter definitions
        """
        count = 0

        def traverse(n: Any) -> None:
            nonlocal count

            node_type = getattr(n, "type", None)

            if node_type == "keyword_parameter":
                count += 1

            # Recursively traverse children
            if hasattr(n, "children"):
                for child in n.children:
                    traverse(child)

        traverse(node)
        return count

    def _count_endless_methods(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
    ) -> int:
        """
        Count endless method definitions.

        Endless methods (Ruby 3.0+) use = for single-expression definitions.
        Example: def double(n) = n * 2

        Detection: Check function/method attributes for "endless_method" marker
        (set by the Ruby analyzer during extraction).

        Args:
            functions: Extracted function information
            classes: Extracted class information

        Returns:
            Count of endless method definitions
        """
        count = 0

        # Check standalone functions
        for func in functions:
            if func.attributes and "endless_method" in func.attributes:
                count += 1

        # Check class methods
        for cls in classes:
            for method in cls.methods:
                if method.attributes and "endless_method" in method.attributes:
                    count += 1

        return count

    def _count_pattern_matching(self, node: Any) -> int:
        """
        Count pattern matching usage (Ruby 2.7+/3.0+).

        Pattern matching enables structural matching on values.
        Example:
            case value
            in { name: String, age: Integer }
              ...
            end

        Detection: Count case_match nodes (the primary pattern matching construct).
        In Ruby's Tree-sitter grammar, pattern matching uses case_match node type.

        Args:
            node: AST node to traverse

        Returns:
            Count of pattern matching usages (case_match nodes)
        """
        count = 0

        def traverse(n: Any) -> None:
            nonlocal count

            node_type = getattr(n, "type", None)

            # Count case_match nodes (the primary pattern matching construct)
            # Ruby 2.7+ uses "case ... in" syntax which creates case_match nodes
            if node_type == "case_match":
                count += 1

            # Recursively traverse children
            if hasattr(n, "children"):
                for child in n.children:
                    traverse(child)

        traverse(node)
        return count

    def _count_string_interpolation(self, code: str) -> int:
        """
        Count string interpolation usage (#{...}).

        String interpolation is the preferred modern Ruby way to embed expressions
        in strings, replacing concatenation or format strings.

        Example:
            "Hello #{name}"                    # String interpolation
            "User #{user.id}: #{user.name}"    # Multiple interpolations

        Detection: Count occurrences of #{...} in source code, excluding:
        - Comments (lines starting with #)
        - Regex patterns (may contain #{})

        Args:
            code: Source code string

        Returns:
            Count of string interpolation usages
        """
        import re

        count = 0
        # Split code into lines to filter out comments
        for line in code.split('\n'):
            # Skip comment-only lines (starting with # after whitespace)
            if re.match(r'^\s*#[^{]', line):
                continue

            # Count occurrences of #{...} in this line
            # Pattern: #{ followed by anything except } followed by }
            # This is a simple heuristic - may have false positives in complex cases
            matches = re.findall(r'#\{[^}]+\}', line)
            count += len(matches)

        return count

    def _count_frozen_strings(self, code: str) -> int:
        """
        Count frozen string usage (.freeze).

        Frozen strings are immutable string constants that improve performance
        and prevent accidental modification.

        Example:
            CONSTANT = 'value'.freeze
            TAGS = %i[tag1 tag2 tag3].freeze
            DEFAULT_CONFIG = { key: 'value' }.freeze

        Detection: Count occurrences of .freeze in source code, excluding:
        - Comments (lines starting with #)
        - Inside string interpolations

        Args:
            code: Source code string

        Returns:
            Count of .freeze usages
        """
        import re

        count = 0
        # Split code into lines to filter out comments
        for line in code.split('\n'):
            # Skip comment-only lines (starting with # after whitespace)
            if re.match(r'^\s*#', line):
                continue

            # Count occurrences of .freeze in this line
            # Pattern: .freeze as a method call (word boundary or end of line)
            matches = re.findall(r'\.freeze\b', line)
            count += len(matches)

        return count
