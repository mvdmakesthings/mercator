"""
Dead Code Extractor - Detects Unused Methods via Reachability Analysis.

Dead code refers to methods that are never called during program execution.
Identifying dead code helps:
- Reduce maintenance burden
- Improve code clarity
- Identify potential bugs (forgotten code paths)
- Reduce codebase size

This extractor uses call graph analysis with entry point detection to identify
methods that are unreachable from any entry point (Main, constructors, public API, etc.).

Recommended thresholds:
- 0-5%: Excellent (minimal dead code)
- 6-10%: Good (acceptable level)
- 11-20%: Fair (review recommended)
- 20%+: Poor (significant cleanup needed)

Note: This analysis is conservative. It may report false positives for:
- Methods called via reflection
- Delegate/callback methods
- Event handlers
- Methods called from external assemblies
"""

from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import (
    validate_context,
    create_empty_metrics_result,
    safe_divide,
)
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class DeadCodeExtractor:
    """
    Extracts dead code metrics using reachability analysis.

    Performs breadth-first search from entry points through the call graph
    to identify unreachable (dead) methods.

    Metrics calculated:
    - dead_methods: Count of unreachable methods
    - percent_dead_methods: Percentage of methods that are dead
    - dead_methods_details: List of {class, method} dicts for each dead method

    Dependencies:
    - call_graph: Requires CallGraphExtractor for call graph and entry points
    """

    name = "dead_code"
    depends_on: List[str] = ["call_graph"]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate dead code metrics using reachability analysis.

        Args:
            code: Source code string (not used)
            classes: Extracted class information from analyzers
            functions: Extracted function information from analyzers
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing call_graph and entry_points from CallGraphExtractor

        Returns:
            Dictionary containing:
            - dead_methods: Count of unreachable methods
            - percent_dead_methods: Percentage of dead methods (0-100)
            - dead_methods_details: List of {class, method} for each dead method
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Validate context and return empty result if invalid
        if not validate_context(context, ["call_graph", "entry_points"]):
            return create_empty_metrics_result(
                ["dead_methods", "percent_dead_methods", "dead_methods_details"]
            )

        # After validation, context is guaranteed to be non-None
        assert context is not None, "Context should not be None after validation"

        # Get call graph and entry points from CallGraphExtractor
        call_graph = context.get("call_graph", {})
        entry_points = context.get("entry_points", [])
        method_locations = context.get("method_locations", {})

        if not call_graph:
            # Empty call graph - no methods to analyze
            return create_empty_metrics_result(
                ["dead_methods", "percent_dead_methods", "dead_methods_details"]
            )

        # Perform reachability analysis from entry points
        reachable_methods = self._compute_reachable_methods(call_graph, entry_points)

        # Dead methods = all methods - reachable methods
        all_methods = set(call_graph.keys())
        dead_methods = all_methods - reachable_methods

        # Calculate percentage using safe_divide
        total_methods = len(all_methods)
        percent_dead = safe_divide(len(dead_methods), total_methods) * 100

        # Build detailed list with class and method names
        dead_methods_details = self._build_details_list(dead_methods, method_locations)

        return {
            "dead_methods": len(dead_methods),
            "percent_dead_methods": round(percent_dead, 2),
            "dead_methods_details": dead_methods_details,
        }

    def _compute_reachable_methods(
        self, call_graph: Dict[str, List[str]], entry_points: List[str]
    ) -> Set[str]:
        """
        Compute all methods reachable from entry points using BFS.

        Args:
            call_graph: Forward call graph {caller: [callees]}
            entry_points: List of entry point method names

        Returns:
            Set of method names that are reachable from entry points
        """
        reachable = set()
        queue = list(entry_points)

        # BFS from all entry points
        while queue:
            current = queue.pop(0)

            # Skip if already visited
            if current in reachable:
                continue

            # Mark as reachable
            reachable.add(current)

            # Get all methods called by this method
            callees = call_graph.get(current, [])

            # For each callee, check if it's a qualified name in call_graph
            for callee in callees:
                # Callee might be unqualified (just method name)
                # Need to find matching qualified names in call_graph
                matching_methods = [
                    method for method in call_graph.keys() if method.endswith(f".{callee}") or method == callee
                ]

                for matched_method in matching_methods:
                    if matched_method not in reachable:
                        queue.append(matched_method)

        return reachable

    def _build_details_list(
        self, dead_methods: Set[str], method_locations: Dict[str, tuple]
    ) -> List[Dict[str, str]]:
        """
        Build detailed list of dead methods with class and method names.

        Args:
            dead_methods: Set of dead method qualified names
            method_locations: Dict mapping qualified_name -> (class_name, method_name)

        Returns:
            List of dicts with 'class' and 'method' keys
        """
        details = []

        for qualified_name in sorted(dead_methods):
            # Try to get from method_locations first
            if qualified_name in method_locations:
                class_name, method_name = method_locations[qualified_name]
                if class_name:
                    details.append({"class": class_name, "method": method_name})
                else:
                    # Standalone function
                    details.append({"class": "", "method": method_name})
            else:
                # Fallback: parse qualified name
                if "." in qualified_name:
                    class_name, method_name = qualified_name.rsplit(".", 1)
                    details.append({"class": class_name, "method": method_name})
                else:
                    # Unqualified name (standalone function)
                    details.append({"class": "", "method": qualified_name})

        return details
