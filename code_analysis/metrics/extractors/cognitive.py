"""
Cognitive Complexity Metrics Extractor.

Calculates cognitive complexity according to the SonarSource specification, which measures
how difficult code is to understand rather than just the number of execution paths.

Cognitive Complexity vs Cyclomatic Complexity:
----------------------------------------------
While cyclomatic complexity measures the number of linearly independent paths through code
(testability), cognitive complexity measures how difficult the code is to understand
(readability/maintainability). Key differences:

1. **Nesting Penalty**: Cognitive complexity adds +1 for each level of nesting, recognizing
   that nested code is harder to understand. Cyclomatic complexity treats all decision
   points equally.

2. **Boolean Operators**: Cognitive complexity increments for each boolean operator (&&, ||)
   in a sequence, but doesn't add nesting. Cyclomatic complexity may count these differently.

3. **Shorthand Structures**: Cognitive complexity ignores some shorthand structures like
   null-coalescing operators (??), optional chaining (?.), that condense multiple lines
   into one readable expression.

4. **Linear Flow**: Only structures that break the linear (top-to-bottom, left-to-right)
   flow of code increment the score.

The Algorithm (SonarSource Standard):
-------------------------------------
Cognitive Complexity is calculated by traversing the AST and applying these rules:

1. **Base Increment (+1)**: Add 1 for each control flow structure that breaks linear flow:
   - if, elif, else if, else
   - Ternary operators (? :)
   - switch, case statements
   - for, while, do-while loops
   - catch, except blocks
   - break/continue with labels (some languages)

2. **Nesting Penalty (+nesting_level)**: When the above structures are nested inside each
   other, add the current nesting level as an additional increment:
   - An if inside an if: +1 (base) +1 (nesting) = +2
   - An if inside an if inside an if: +1 (base) +2 (nesting) = +3

3. **Boolean Operators (+1, no nesting)**: Each boolean operator in a sequence adds +1,
   but does NOT add nesting penalty:
   - if (a && b && c): +1 (if) +2 (&&) = +3
   - Note: The first operator starts the sequence, subsequent ones increment

4. **Ignored Structures**: These do NOT increment complexity:
   - Function/method declarations (except lambdas in expressions)
   - Class declarations
   - Shorthand operators: ??, ?., ?.[], etc.
   - Simple else clauses (in some interpretations)

5. **Nesting Increases**: The following structures increase the nesting level for their
   children without adding their own increment:
   - Methods/functions (nesting starts at 0 inside method body)
   - Lambdas/closures in expression context
   - Some language-specific structures

Recommended Thresholds:
----------------------
- 0-5: Simple, easy to understand
- 6-10: Manageable complexity
- 11-15: Moderate complexity, consider refactoring (SonarQube default limit)
- 16-25: High complexity, refactoring recommended
- 25+: Very high complexity, difficult to maintain

Example Calculation:
-------------------
```python
def example(a, b, c):          # nesting = 0
    if a:                       # +1 (if at nesting 0)
        for x in range(10):     # +2 (+1 for loop, +1 for nesting)
            if b:               # +3 (+1 for if, +2 for nesting)
                print(x)

    if c and d:                 # +2 (+1 for if, +1 for &&)
        return True

    return False
# Total Cognitive Complexity: 1 + 2 + 3 + 2 = 8
```

References:
----------
- SonarSource Cognitive Complexity white paper: https://www.sonarsource.com/resources/cognitive-complexity/
- SonarQube documentation: https://docs.sonarqube.org/
"""

from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)
from code_analysis.utils.extractor_helpers import (
    create_empty_metrics_result,
    safe_divide,
)


class CognitiveComplexityExtractor:
    """
    Extracts cognitive complexity metrics from code using Tree-sitter AST.

    Implements the SonarSource Cognitive Complexity algorithm which measures
    code understandability rather than just testability.

    Key features:
    - Nesting penalties for nested control structures
    - Boolean operator sequences increment complexity
    - Ignores shorthand structures that maintain readability

    Metrics calculated:
    - max_cognitive_complexity: Highest complexity across all methods
    - avg_cognitive_complexity: Average complexity across all methods
    - high_cognitive_functions_count: Count of methods with complexity > 15
    - cognitive_complexity_per_method: Dict mapping method name -> complexity
    - cognitive_complexity_per_class: Dict mapping class name -> total complexity

    Dependencies:
    - None (uses AST from analyzers)
    """

    name = "cognitive_complexity"
    depends_on: List[str] = []

    # Control flow structures that add +1 + nesting penalty
    CONTROL_FLOW_NODES: Set[str] = {
        # Conditional statements
        "if_statement",
        "if_expression",
        # Note: else_clause does NOT add complexity (SonarSource standard)
        "elif_clause",
        "elseif_clause",
        "else_if_clause",
        # Loop statements
        "for_statement",
        "for_in_statement",
        "for_of_statement",
        "foreach_statement",
        "while_statement",
        "do_statement",
        # Switch/case
        "switch_statement",
        # Note: case_statement does NOT add complexity (only switch does)
        "switch_expression",
        # Ternary operators
        "conditional_expression",
        "ternary_expression",
        # Try-catch
        "catch_clause",
        "except_clause",
        "rescue_clause",
        # Ruby-specific
        "unless",
        "until",
        "case",  # Ruby case statement
        "when",  # Ruby when clause (does add complexity)
        # Jump statements with labels (some languages)
        "break_statement",  # Only if has label
        "continue_statement",  # Only if has label
    }

    # Structures that increase nesting level but don't add their own increment
    NESTING_INCREMENTERS: Set[str] = {
        "lambda",
        "lambda_expression",
        "arrow_function",
        "function_expression",
        "block",  # In some contexts
    }

    # Boolean operators that add +1 (no nesting penalty)
    BOOLEAN_OPERATORS: Set[str] = {"&&", "||", "and", "or"}

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate cognitive complexity metrics.

        Traverses the AST to measure cognitive complexity for each method,
        applying SonarSource's algorithm with nesting penalties and boolean
        operator handling.

        Args:
            code: Source code string (not used directly)
            classes: Extracted class information (used for method names and structure)
            functions: Extracted function information (used for method names and structure)
            ast_root: Tree-sitter AST root node (required for accurate calculation)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_cognitive_complexity: Maximum complexity across all methods
            - avg_cognitive_complexity: Average complexity (rounded to 2 decimals)
            - high_cognitive_functions_count: Count of methods with complexity > 15
            - cognitive_complexity_per_method: Dict of method name -> complexity
            - cognitive_complexity_per_class: Dict of class name -> total complexity

        Example:
            >>> result = extractor.extract(code, classes, functions, ast_root)
            >>> print(result["avg_cognitive_complexity"])
            8.5
            >>> print(result["high_cognitive_functions_count"])
            3
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if ast_root is None:
            # Without AST, fall back to estimation
            return self._estimate_complexity(classes, functions)

        # Find all method/function nodes in the AST
        method_nodes = self._find_method_nodes(ast_root)

        # If no methods AND no classes/functions in metadata, return empty
        if not method_nodes and not classes and not functions:
            return create_empty_metrics_result([
                "max_cognitive_complexity",
                "avg_cognitive_complexity",
                "high_cognitive_functions_count",
                "cognitive_complexity_per_method",
                "cognitive_complexity_per_class",
            ])

        # Calculate cognitive complexity for each method
        # Strategy: Use FunctionInfo/ClassInfo for method names (like CyclomaticComplexityExtractor)
        # and match with AST nodes by index
        per_method: Dict[str, int] = {}
        per_class: Dict[str, int] = {}
        all_complexities: List[int] = []

        # Track which AST nodes we've used
        node_index = 0

        # Process standalone functions
        for func in functions:
            if node_index < len(method_nodes):
                complexity = self._calculate_cognitive_complexity(method_nodes[node_index])
                node_index += 1
            else:
                # Fallback if we run out of nodes
                complexity = 0

            per_method[func.name] = complexity
            all_complexities.append(complexity)

        # Process class methods
        for cls in classes:
            class_total = 0

            for method in cls.methods:
                if node_index < len(method_nodes):
                    complexity = self._calculate_cognitive_complexity(method_nodes[node_index])
                    node_index += 1
                else:
                    # Fallback if we run out of nodes
                    complexity = 0

                method_key = f"{cls.name}.{method.name}"
                per_method[method_key] = complexity
                class_total += complexity
                all_complexities.append(complexity)

            # Always add class to per_class dict, even if empty (total = 0)
            per_class[cls.name] = class_total

        # Calculate aggregates
        if all_complexities:
            max_complexity = max(all_complexities)
            avg_complexity = safe_divide(sum(all_complexities), len(all_complexities))
            high_count = sum(1 for c in all_complexities if c > 15)
        else:
            max_complexity = 0
            avg_complexity = 0.0
            high_count = 0

        return {
            "max_cognitive_complexity": max_complexity,
            "avg_cognitive_complexity": round(avg_complexity, 2),
            "high_cognitive_functions_count": high_count,
            "cognitive_complexity_per_method": per_method,
            "cognitive_complexity_per_class": per_class,
        }

    def _find_method_nodes(self, root: Any) -> List[Any]:
        """
        Recursively find all method/function definition nodes in the AST.

        Searches for nodes that represent method/function declarations across
        multiple languages (Python, C#, JavaScript, TypeScript, Ruby).

        Args:
            root: AST node to search from

        Returns:
            List of AST nodes representing method/function definitions
        """
        # Node types that represent method/function declarations
        METHOD_NODE_TYPES = {
            # Python
            "function_definition",
            # C#
            "method_declaration",
            "constructor_declaration",
            "local_function_statement",
            # JavaScript/TypeScript
            "function_declaration",
            "method_definition",
            "function",
            # Ruby
            "method",
            "singleton_method",
            # General
            "function_item",  # Rust
        }

        nodes = []

        def traverse(node: Any) -> None:
            if hasattr(node, "type") and node.type in METHOD_NODE_TYPES:
                nodes.append(node)
            # Continue traversing children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return nodes

    def _get_method_name(self, method_node: Any) -> str:
        """
        Extract the method/function name from an AST node.

        Handles different node structures across languages to find the
        identifier node containing the method name.

        Args:
            method_node: AST node representing a method/function

        Returns:
            Method name as string, or "unknown" if unable to extract
        """
        # Common identifier node types
        IDENTIFIER_TYPES = {"identifier", "property_identifier", "field_identifier"}

        # Search immediate children for identifier
        if hasattr(method_node, "children"):
            for child in method_node.children:
                if hasattr(child, "type") and child.type in IDENTIFIER_TYPES:
                    if hasattr(child, "text"):
                        return child.text.decode("utf-8") if isinstance(child.text, bytes) else str(child.text)

        return "unknown"

    def _calculate_cognitive_complexity(self, method_node: Any) -> int:
        """
        Calculate cognitive complexity for a single method/function.

        Traverses the method's AST subtree, tracking nesting level and applying
        the SonarSource algorithm:
        - +1 for each control flow structure
        - +nesting_level for nested structures
        - +1 for each boolean operator (no nesting penalty)

        Args:
            method_node: AST node representing a method/function

        Returns:
            Cognitive complexity score for the method
        """
        complexity = 0

        def traverse_node(node: Any, nesting_level: int = 0) -> int:
            """
            Recursively traverse AST node and accumulate cognitive complexity.

            Args:
                node: Current AST node
                nesting_level: Current nesting depth

            Returns:
                Complexity contribution from this node and its children
            """
            node_complexity = 0

            if not hasattr(node, "type"):
                return 0

            node_type = node.type

            # Check if this is a control flow structure
            if node_type in self.CONTROL_FLOW_NODES:
                # Add base increment + nesting penalty
                increment = 1 + nesting_level
                node_complexity += increment

                # This structure increases nesting for its children
                new_nesting = nesting_level + 1
            else:
                # No change to nesting
                new_nesting = nesting_level

            # Check for boolean operators
            if node_type in {"binary_expression", "binary_operator", "boolean_operator"}:
                if self._is_boolean_operator(node):
                    # Boolean operators add +1 but don't increase nesting
                    node_complexity += 1

            # Handle labeled break/continue (increment if has label)
            if node_type in {"break_statement", "continue_statement"}:
                if self._has_label(node):
                    node_complexity += 1 + nesting_level

            # Recursively process children
            if hasattr(node, "children"):
                for child in node.children:
                    # Special handling: elif/else clauses should be at same level as parent if
                    # They are alternative branches, not nested structures
                    child_nesting = new_nesting
                    if node_type in {"if_statement", "if_expression"} and hasattr(child, "type"):
                        if child.type in {"elif_clause", "elseif_clause", "else_if_clause", "else_clause"}:
                            # Use parent's nesting level, not incremented
                            child_nesting = nesting_level

                    node_complexity += traverse_node(child, child_nesting)

            return node_complexity

        # Start traversal from method body (nesting level 0)
        complexity = traverse_node(method_node, 0)

        return complexity

    def _is_boolean_operator(self, node: Any) -> bool:
        """
        Check if an AST node represents a boolean operator (&&, ||, and, or).

        Args:
            node: AST node to check

        Returns:
            True if node is a boolean operator, False otherwise
        """
        if not hasattr(node, "children"):
            return False

        # Check if any child is an operator token with boolean text
        for child in node.children:
            if hasattr(child, "type") and child.type in {"&&", "||", "and", "or"}:
                return True

            # Check node text directly
            if hasattr(child, "text"):
                text = child.text
                if isinstance(text, bytes):
                    text = text.decode("utf-8")
                if text in self.BOOLEAN_OPERATORS:
                    return True

        return False

    def _has_label(self, node: Any) -> bool:
        """
        Check if a break/continue statement has a label.

        Labeled break/continue statements add to cognitive complexity because
        they break linear flow in a non-obvious way.

        Args:
            node: AST node representing break/continue

        Returns:
            True if statement has a label, False otherwise
        """
        if not hasattr(node, "children"):
            return False

        # Label is typically an identifier child after the keyword
        for child in node.children:
            if hasattr(child, "type") and child.type in {"identifier", "label"}:
                return True

        return False

    def _estimate_complexity(
        self, classes: List[ClassInfo], functions: List[FunctionInfo]
    ) -> Dict[str, Any]:
        """
        Fallback estimation when AST is not available.

        Uses function metrics if available (from previous analysis), otherwise
        returns conservative estimates based on typical code complexity.

        Args:
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            Dictionary with estimated cognitive complexity metrics
        """
        per_method: Dict[str, int] = {}
        per_class: Dict[str, int] = {}
        all_complexities: List[int] = []

        # Try to use existing cyclomatic complexity as a rough proxy
        # (Cognitive complexity is typically 1.5-2x cyclomatic complexity)

        # Process standalone functions
        for func in functions:
            if func.metrics and "cyclomatic_complexity" in func.metrics:
                # Rough estimate: cognitive ≈ cyclomatic * 1.5
                estimated = int(func.metrics["cyclomatic_complexity"] * 1.5)
            else:
                # Default estimate for unknown function
                estimated = 3

            per_method[func.name] = estimated
            all_complexities.append(estimated)

        # Process class methods
        for cls in classes:
            class_total = 0

            for method in cls.methods:
                if method.metrics and "cyclomatic_complexity" in method.metrics:
                    estimated = int(method.metrics["cyclomatic_complexity"] * 1.5)
                else:
                    estimated = 3

                method_key = f"{cls.name}.{method.name}"
                per_method[method_key] = estimated
                class_total += estimated
                all_complexities.append(estimated)

            per_class[cls.name] = class_total

        # Calculate aggregates
        if all_complexities:
            max_complexity = max(all_complexities)
            avg_complexity = safe_divide(sum(all_complexities), len(all_complexities))
            high_count = sum(1 for c in all_complexities if c > 15)
        else:
            max_complexity = 0
            avg_complexity = 0.0
            high_count = 0

        return {
            "max_cognitive_complexity": max_complexity,
            "avg_cognitive_complexity": round(avg_complexity, 2),
            "high_cognitive_functions_count": high_count,
            "cognitive_complexity_per_method": per_method,
            "cognitive_complexity_per_class": per_class,
        }
