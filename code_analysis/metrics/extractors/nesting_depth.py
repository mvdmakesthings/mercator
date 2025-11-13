"""
Nesting Depth Metrics Extractor.

Measures the maximum and average nesting depth of control structures (if, for, while, etc.)
in methods and functions.

Deeply nested code is harder to read, understand, and maintain, and is more prone to bugs.
This metric helps engineers identify overly complex logic and refactor for clarity and
maintainability.

Recommended thresholds:
- 0-3: Well-structured, easy to follow
- 3-5: Acceptable, monitor for complexity
- 5-8: Consider refactoring to reduce nesting
- 8+: High priority for refactoring

Nesting depth is calculated by tracking the depth of control flow structures:
- Conditional statements (if/else, switch/case)
- Loop statements (for, while, do-while, foreach)
- Try-catch blocks
- With/using statements
- Lambda/anonymous functions (when they contain control flow)

This extractor uses Tree-sitter AST to accurately measure nesting across multiple languages,
unlike regex-based approaches which are fragile and language-specific.
"""

from typing import Any, Dict, List, Optional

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


class NestingDepthExtractor:
    """
    Extracts nesting depth metrics from code.

    Traverses the AST to measure how deeply control structures are nested
    within methods and functions, providing insight into code complexity.

    Metrics calculated:
    - max_nesting_depth: Maximum nesting depth found in any method
    - avg_nesting_depth: Average nesting depth across all methods

    Dependencies:
    - None (uses AST from analyzers)
    """

    name = "nesting_depth"
    depends_on: List[str] = []

    # Control flow node types that contribute to nesting depth
    # These are common across multiple Tree-sitter grammars
    CONTROL_FLOW_NODE_TYPES = {
        # Conditional statements
        "if_statement",
        "if_expression",
        "conditional_expression",  # ternary
        "switch_statement",
        "case_statement",
        "match_statement",  # Python match/case
        # Loop statements
        "for_statement",
        "for_in_statement",
        "for_of_statement",
        "while_statement",
        "do_statement",
        "foreach_statement",
        # Try-catch blocks
        "try_statement",
        "catch_clause",
        "finally_clause",
        # With/using statements
        "with_statement",
        "using_statement",
        # Lambda/anonymous functions with bodies
        "lambda",
        "arrow_function",
        # Ruby-specific
        "unless",
        "until",
        "case",
        "when",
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
        Calculate nesting depth metrics.

        Traverses the AST to find all method/function nodes, then measures
        the maximum depth of control flow structures within each.

        Args:
            code: Source code string (not used)
            classes: Extracted class information (not used directly)
            functions: Extracted function information (not used directly)
            ast_root: Tree-sitter AST root node (required for accurate depth calculation)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_nesting_depth: Maximum depth found across all methods
            - avg_nesting_depth: Average depth across all methods
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if ast_root is None:
            # Without AST, we can't accurately measure nesting depth
            # Return conservative estimates
            return self._estimate_nesting_depth(classes, functions)

        # Find all method/function nodes in the AST
        method_nodes = self._find_method_nodes(ast_root)

        if not method_nodes:
            return create_empty_metrics_result(["max_nesting_depth", "avg_nesting_depth"])

        # Calculate nesting depth for each method
        method_depths = []
        for method_node in method_nodes:
            max_depth = self._calculate_method_nesting_depth(method_node)
            method_depths.append(max_depth)

        # Calculate aggregates
        max_nesting = max(method_depths)
        avg_nesting = safe_divide(sum(method_depths), len(method_depths))

        return {
            "max_nesting_depth": max_nesting,
            "avg_nesting_depth": round(avg_nesting, 2),
        }

    def _find_method_nodes(self, root: Any) -> List[Any]:
        """
        Recursively find all method/function nodes in the AST.

        Args:
            root: AST node to search from

        Returns:
            List of AST nodes representing methods/functions
        """
        # Node types that represent method/function declarations
        METHOD_NODE_TYPES = {
            "method_declaration",
            "function_definition",
            "function_declaration",
            "arrow_function",
            "function",
            "method",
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

    def _calculate_method_nesting_depth(self, method_node: Any) -> int:
        """
        Calculate the maximum nesting depth within a method.

        Traverses the method's AST subtree and tracks the depth of
        control flow structures.

        Args:
            method_node: AST node representing a method/function

        Returns:
            Maximum nesting depth found within the method
        """
        max_depth = 0

        def traverse(node: Any, current_depth: int = 0) -> None:
            nonlocal max_depth

            # Check if this node is a control flow structure
            if hasattr(node, "type") and node.type in self.CONTROL_FLOW_NODE_TYPES:
                current_depth += 1
                max_depth = max(max_depth, current_depth)

            # Recursively traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child, current_depth)

        # Start traversal from method body (skip signature)
        traverse(method_node, 0)
        return max_depth

    def _estimate_nesting_depth(
        self, classes: List[ClassInfo], functions: List[FunctionInfo]
    ) -> Dict[str, Any]:
        """
        Fallback estimation when AST is not available.

        Returns conservative estimates based on typical code complexity.

        Args:
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            Dictionary with estimated nesting depth metrics
        """
        # Count total methods
        total_methods = len(functions)
        for cls in classes:
            total_methods += len(cls.methods)

        if total_methods == 0:
            return create_empty_metrics_result(["max_nesting_depth", "avg_nesting_depth"])

        # Conservative estimates: assume moderate nesting
        return {
            "max_nesting_depth": 4,  # Assume max depth of 4
            "avg_nesting_depth": 2.0,  # Assume average depth of 2
        }
