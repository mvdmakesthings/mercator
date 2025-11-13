"""
Method Length Metrics Extractor.

Measures the number of lines in each method, reporting max, min, and average method length.

Long methods are harder to understand, test, and maintain. Shorter, focused methods are a
hallmark of clean, maintainable code. This metric helps engineers identify candidates for
refactoring and improve code readability.

Recommended thresholds:
- 1-20 lines: Well-focused, easy to understand
- 21-50 lines: Acceptable, monitor for complexity
- 51-100 lines: Consider refactoring into smaller methods
- 100+ lines: High priority for refactoring

Method length is calculated as the number of lines between the method's opening and closing,
including:
- Code statements
- Comments within the method
- Blank lines within the method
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


class MethodLengthExtractor:
    """
    Extracts method length metrics from code.

    Calculates the line count for each method and aggregates statistics
    at the class and file levels.

    Metrics calculated:
    - max_method_length: Length of the longest method
    - min_method_length: Length of the shortest meaningful method
    - avg_method_length: Average length across all methods
    - method_length_per_class: Total method lines grouped by class
    """

    name = "method_length"
    depends_on: List[str] = []

    # Node types that represent method/function declarations across languages
    METHOD_NODE_TYPES = {
        "method_declaration",  # C#, Java
        "function_definition",  # Python
        "function_declaration",  # JavaScript, TypeScript, C
        "arrow_function",  # JavaScript, TypeScript
        "function",  # Ruby
        "method",  # Ruby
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
        Calculate method length metrics.

        Uses Tree-sitter AST to accurately count lines for each method,
        matching AST nodes to the already-extracted FunctionInfo objects.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Tree-sitter AST root node (required for accurate line counting)
            context: Optional context dict

        Returns:
            Dictionary containing:
            - max_method_length: Maximum method length in lines
            - min_method_length: Minimum method length in lines (>0)
            - avg_method_length: Average method length across all methods
            - method_length_per_class: Dict mapping class names to total method lines
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # If AST is not available, fall back to signature-based estimation
        if ast_root is None:
            return self._estimate_from_signatures(classes, functions)

        # Extract method line counts from AST
        method_lengths = self._extract_method_lengths_from_ast(
            ast_root, classes, functions
        )

        # If no methods found, return zeros
        if not method_lengths:
            return create_empty_metrics_result(
                ["max_method_length", "min_method_length", "avg_method_length", "method_length_per_class"]
            )

        # Calculate aggregates
        all_lengths = [length for _, length in method_lengths]
        class_totals: Dict[str, int] = {}

        # Group by class
        for method_id, length in method_lengths:
            if "." in method_id:  # Class method (e.g., "ClassName.MethodName")
                class_name = method_id.split(".")[0]
                class_totals[class_name] = class_totals.get(class_name, 0) + length

        return {
            "max_method_length": max(all_lengths),
            "min_method_length": min(all_lengths),
            "avg_method_length": round(safe_divide(sum(all_lengths), len(all_lengths)), 2),
            "method_length_per_class": class_totals,
        }

    def _extract_method_lengths_from_ast(
        self,
        ast_root: Any,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
    ) -> List[tuple[str, int]]:
        """
        Extract method lengths by traversing the AST.

        Walks the AST to find method nodes, calculates their line spans,
        and matches them to FunctionInfo objects.

        Args:
            ast_root: Tree-sitter AST root node
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            List of tuples (method_identifier, line_count)
        """
        method_lengths = []

        # Build a mapping of method names to their context for matching
        # Standalone functions
        function_map = {func.name: ("", func) for func in functions}

        # Class methods
        for cls in classes:
            for method in cls.methods:
                method_id = f"{cls.name}.{method.name}"
                function_map[method.name] = (cls.name, method)
                function_map[method_id] = (cls.name, method)

        # Traverse AST to find method nodes
        method_nodes = self._find_method_nodes(ast_root)

        for node in method_nodes:
            method_name = self._get_method_name_from_node(node)
            if not method_name:
                continue

            # Calculate line count
            start_line = node.start_point[0]  # Row is first element of start_point
            end_line = node.end_point[0]  # Row is first element of end_point
            line_count = end_line - start_line + 1

            # Match to function info and create identifier
            if method_name in function_map:
                class_name, _ = function_map[method_name]
                if class_name:
                    method_id = f"{class_name}.{method_name}"
                else:
                    method_id = method_name

                method_lengths.append((method_id, line_count))

        return method_lengths

    def _find_method_nodes(self, root: Any) -> List[Any]:
        """
        Recursively find all method/function nodes in the AST.

        Args:
            root: AST node to search from

        Returns:
            List of AST nodes representing methods/functions
        """
        nodes = []

        def traverse(node: Any) -> None:
            if hasattr(node, 'type') and node.type in self.METHOD_NODE_TYPES:
                nodes.append(node)
            # Continue traversing children
            if hasattr(node, 'children'):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return nodes

    def _get_method_name_from_node(self, node: Any) -> Optional[str]:
        """
        Extract method name from a method node.

        Handles different language-specific AST structures.

        Args:
            node: AST node representing a method/function

        Returns:
            Method name as string, or None if not found
        """
        # Look for identifier nodes in children
        for child in node.children:
            if child.type == "identifier":
                return child.text.decode("utf-8") if isinstance(child.text, bytes) else child.text
            # For some languages, the name might be nested
            if child.type == "name":
                return child.text.decode("utf-8") if isinstance(child.text, bytes) else child.text

        return None

    def _estimate_from_signatures(
        self,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
    ) -> Dict[str, Any]:
        """
        Fallback method to estimate method lengths from signatures.

        When AST is not available, estimates based on typical method sizes.
        This is a rough approximation and should be avoided when possible.

        Args:
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            Dictionary with estimated metrics
        """
        # Count total methods
        total_methods = len(functions)
        for cls in classes:
            total_methods += len(cls.methods)

        if total_methods == 0:
            return create_empty_metrics_result(
                ["max_method_length", "min_method_length", "avg_method_length", "method_length_per_class"]
            )

        # Rough estimate: assume average method is 10 lines
        estimated_avg = 10
        estimated_max = estimated_avg * 2
        estimated_min = max(1, estimated_avg // 2)

        class_estimates = {}
        for cls in classes:
            if cls.methods:
                class_estimates[cls.name] = len(cls.methods) * estimated_avg

        return {
            "max_method_length": estimated_max,
            "min_method_length": estimated_min,
            "avg_method_length": float(estimated_avg),
            "method_length_per_class": class_estimates,
        }
