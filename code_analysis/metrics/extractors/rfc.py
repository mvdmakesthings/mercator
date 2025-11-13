"""
Response For Class (RFC) Metrics Extractor.

Measures the number of methods that can execute in response to a message received by an object.
RFC is a key metric in object-oriented design (Chidamber & Kemerer, 1994).

RFC = Number of methods in class + Number of unique methods called by class

High RFC indicates:
- Class has many responsibilities (potential SRP violation)
- Complex interactions with other classes
- Higher testing complexity
- Reduced maintainability

Recommended thresholds:
- 0-20: Low complexity (good)
- 21-50: Moderate complexity (acceptable)
- 51-100: High complexity (review recommended)
- 100+: Very high complexity (refactoring advised)

This extractor uses Tree-sitter AST to identify method calls accurately across multiple
languages, avoiding regex false positives for constructors, property accesses, etc.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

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


class RFCExtractor:
    """
    Extracts Response For Class (RFC) metrics from code.

    Analyzes method definitions and method call expressions to calculate
    the response set for each class.

    Metrics calculated:
    - max_rfc: Maximum RFC value across all classes
    - avg_rfc: Average RFC value across all classes
    - rfc_per_class: Dictionary mapping class names to their RFC values

    Dependencies:
    - None (uses AST and extracted ClassInfo from analyzers)
    """

    name = "rfc"
    depends_on: List[str] = []

    # Method call node types across different languages
    METHOD_CALL_NODE_TYPES = {
        # C#/Java/JavaScript/TypeScript
        "method_invocation",
        "invocation_expression",
        "call_expression",
        # Python
        "call",
        # Ruby
        "method_call",
        # Generic
        "function_call",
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
        Calculate RFC metrics for all classes in the code.

        Args:
            code: Source code string (not used)
            classes: Extracted class information from analyzers
            functions: Extracted function information (not used)
            ast_root: Tree-sitter AST root node (optional, improves accuracy)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_rfc: Highest RFC value
            - avg_rfc: Average RFC value
            - rfc_per_class: Per-class RFC values
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not classes:
            return create_empty_metrics_result(["max_rfc", "avg_rfc", "rfc_per_class"])

        rfc_per_class: Dict[str, int] = {}

        # If AST is available, we can count method calls accurately
        if ast_root:
            # Build mapping from class name to class AST node
            class_nodes = self._find_class_nodes_with_names(ast_root)
            class_node_map = {name: node for name, node in class_nodes}

            for cls in classes:
                # Get the class's AST node if available
                class_node = class_node_map.get(cls.name)

                if class_node:
                    # Count unique method calls in the class
                    method_calls = self._count_unique_method_calls(class_node)
                else:
                    # Fallback: estimate based on class size
                    method_calls = self._estimate_method_calls(cls)

                # RFC = own methods + unique methods called
                own_methods = len(cls.methods)
                rfc = own_methods + method_calls

                rfc_per_class[cls.name] = rfc
        else:
            # Without AST, use estimation based on class complexity
            for cls in classes:
                method_calls = self._estimate_method_calls(cls)
                own_methods = len(cls.methods)
                rfc = own_methods + method_calls
                rfc_per_class[cls.name] = rfc

        # Calculate aggregates
        rfc_values = list(rfc_per_class.values())
        max_rfc = max(rfc_values) if rfc_values else 0
        avg_rfc = safe_divide(sum(rfc_values), len(rfc_values))

        return {
            "max_rfc": max_rfc,
            "avg_rfc": round(avg_rfc, 2),
            "rfc_per_class": rfc_per_class,
        }

    def _find_class_nodes_with_names(self, root: Any) -> List[Tuple[str, Any]]:
        """
        Recursively find all class nodes in the AST with their names.

        Args:
            root: AST node to search from

        Returns:
            List of tuples (class_name, class_node)
        """
        CLASS_NODE_TYPES = {
            "class_declaration",
            "class_definition",
            "class",
        }

        nodes = []

        def traverse(node: Any) -> None:
            if hasattr(node, "type") and node.type in CLASS_NODE_TYPES:
                # Try to extract class name from node
                class_name = self._extract_class_name_from_node(node)
                if class_name:
                    nodes.append((class_name, node))
            # Continue traversing children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return nodes

    def _extract_class_name_from_node(self, class_node: Any) -> Optional[str]:
        """
        Extract the class name from a class declaration node.

        Args:
            class_node: AST node representing a class

        Returns:
            Class name if found, None otherwise
        """
        if not hasattr(class_node, "children"):
            return None

        # Look for an identifier child (class name)
        for child in class_node.children:
            if hasattr(child, "type") and child.type == "identifier":
                if hasattr(child, "text"):
                    return child.text.decode("utf-8") if isinstance(child.text, bytes) else child.text

        return None

    def _count_unique_method_calls(self, class_node: Any) -> int:
        """
        Count unique method calls within a class node.

        Args:
            class_node: AST node representing a class

        Returns:
            Number of unique method calls
        """
        method_names: Set[str] = set()

        def traverse(node: Any) -> None:
            # Check if this is a method call node
            if hasattr(node, "type") and node.type in self.METHOD_CALL_NODE_TYPES:
                # Try to extract the method name
                method_name = self._extract_method_name(node)
                if method_name:
                    method_names.add(method_name)

            # Recursively traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(class_node)
        return len(method_names)

    def _extract_method_name(self, call_node: Any) -> Optional[str]:
        """
        Extract the method name from a method call AST node.

        Handles various call patterns:
        - Simple calls: foo()
        - Member calls: obj.foo()
        - Chained calls: obj.bar().foo()

        Args:
            call_node: AST node representing a method call

        Returns:
            Method name if extractable, None otherwise
        """
        if not hasattr(call_node, "children") or not call_node.children:
            return None

        # Try to find an identifier node (method name)
        for child in call_node.children:
            if hasattr(child, "type"):
                # Direct identifier
                if child.type == "identifier":
                    if hasattr(child, "text"):
                        return child.text.decode("utf-8") if isinstance(child.text, bytes) else child.text

                # Member access (e.g., obj.method)
                if child.type in ("member_access_expression", "attribute", "field_expression"):
                    # Look for the method name (rightmost identifier)
                    method_name = self._extract_rightmost_identifier(child)
                    if method_name:
                        return method_name

        return None

    def _extract_rightmost_identifier(self, node: Any) -> Optional[str]:
        """
        Extract the rightmost identifier from a member access expression.

        For "obj.foo.bar()", returns "bar".

        Args:
            node: AST node representing a member access

        Returns:
            Rightmost identifier name
        """
        if not hasattr(node, "children"):
            return None

        # Traverse to find the last identifier
        for child in reversed(node.children):
            if hasattr(child, "type") and child.type == "identifier":
                if hasattr(child, "text"):
                    return child.text.decode("utf-8") if isinstance(child.text, bytes) else child.text

        return None

    def _estimate_method_calls(self, cls: ClassInfo) -> int:
        """
        Estimate the number of method calls when AST is not available.

        Uses heuristics based on class complexity.

        Args:
            cls: Class to estimate for

        Returns:
            Estimated number of unique method calls
        """
        # Heuristic: Assume each method makes ~3 unique external calls on average
        # This is conservative and based on typical OO code patterns
        method_count = len(cls.methods)

        if method_count == 0:
            return 0
        elif method_count <= 2:
            return 2 * method_count  # Small classes: 2 calls per method
        elif method_count <= 5:
            return 3 * method_count  # Medium classes: 3 calls per method
        else:
            return 4 * method_count  # Large classes: 4 calls per method
