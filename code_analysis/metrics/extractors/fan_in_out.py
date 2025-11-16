"""
Fan-In/Fan-Out Metrics Extractor.

Measures the number of functions that call a given function (fan-in) and the number
of functions called by a given function (fan-out). These metrics help engineers
understand code dependencies and identify refactoring opportunities.

Fan-in: High fan-in indicates a function is widely used, which can make it a critical
dependency. Changes to high fan-in methods require careful consideration as they
impact many callers.

Fan-out: High fan-out suggests a function depends on many others, increasing coupling
and complexity. Methods with high fan-out may be candidates for decomposition.

These metrics are based on the call graph infrastructure provided by CallGraphExtractor.

Reference: Henry, S., & Kafura, D. (1981). Software structure metrics based on
information flow. IEEE Transactions on Software Engineering, SE-7(5), 510-518.

Recommended thresholds:
Fan-in:
  - 0-3: Low usage (may indicate unused code or specialized functionality)
  - 4-10: Moderate usage (normal for utility methods)
  - 11-20: High usage (critical dependency)
  - 21+: Very high usage (review for single responsibility)

Fan-out:
  - 0-5: Low coupling (good)
  - 6-10: Moderate coupling (acceptable)
  - 11-15: High coupling (consider refactoring)
  - 16+: Very high coupling (likely violates SRP)
"""

from typing import Any, Dict, List, Optional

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


class FanInOutExtractor:
    """
    Extracts fan-in and fan-out metrics from call graph data.

    Depends on CallGraphExtractor to provide the call graph infrastructure.

    Metrics calculated:
    - max_fan_in: Maximum number of callers for any method
    - avg_fan_in: Average number of callers across all methods
    - max_fan_out: Maximum number of callees for any method
    - avg_fan_out: Average number of callees across all methods

    Dependencies:
    - call_graph: Requires CallGraphExtractor to run first
    """

    name = "fan_in_out"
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
        Calculate fan-in and fan-out metrics from call graph data.

        Args:
            code: Source code string (not used)
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: AST root node (not used)
            context: Context dict containing call_graph and reverse_call_graph
                     from CallGraphExtractor

        Returns:
            Dictionary containing:
            - max_fan_in: Highest fan-in value
            - avg_fan_in: Average fan-in value
            - max_fan_out: Highest fan-out value
            - avg_fan_out: Average fan-out value
        """
        # Validate inputs
        if not self._validate_inputs(code, classes, functions, context):
            return self._empty_metrics()

        # Extract call graphs from context
        call_graph, reverse_call_graph = self._extract_call_graphs(context)

        # Handle empty graphs
        if not call_graph:
            return self._empty_metrics()

        # Calculate fan-in and fan-out metrics
        return self._calculate_fan_metrics(call_graph, reverse_call_graph)

    def _validate_inputs(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        context: Optional[Dict[str, Any]],
    ) -> bool:
        """
        Validate input parameters.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            context: Context dictionary

        Returns:
            True if inputs are valid, False otherwise
        """
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        return validate_context(context, ["call_graph"])

    def _extract_call_graphs(
        self, context: Optional[Dict[str, Any]]
    ) -> tuple[Dict[str, List[str]], Dict[str, List[str]]]:
        """
        Extract call graph and reverse call graph from context.

        Args:
            context: Context dictionary from CallGraphExtractor

        Returns:
            Tuple of (call_graph, reverse_call_graph) dictionaries
        """
        assert context is not None, "Context should not be None after validation"

        call_graph = context.get("call_graph", {})
        reverse_call_graph = context.get("reverse_call_graph", {})

        return call_graph, reverse_call_graph

    def _calculate_fan_metrics(
        self,
        call_graph: Dict[str, List[str]],
        reverse_call_graph: Dict[str, List[str]],
    ) -> Dict[str, Any]:
        """
        Calculate fan-in and fan-out metrics from call graphs.

        Args:
            call_graph: Dictionary mapping methods to their callees
            reverse_call_graph: Dictionary mapping methods to their callers

        Returns:
            Dictionary with fan-in and fan-out metrics
        """
        fan_out_values = []
        fan_in_values = []

        # Calculate for each method in call graph
        for method in call_graph.keys():
            # Fan-out: number of methods this method calls
            callees = call_graph[method]
            fan_out_values.append(len(callees))

            # Fan-in: number of methods that call this method
            callers = reverse_call_graph.get(method, [])
            fan_in_values.append(len(callers))

        # Calculate max and averages
        max_fan_out = max(fan_out_values) if fan_out_values else 0
        avg_fan_out = safe_divide(sum(fan_out_values), len(fan_out_values))

        max_fan_in = max(fan_in_values) if fan_in_values else 0
        avg_fan_in = safe_divide(sum(fan_in_values), len(fan_in_values))

        return {
            "max_fan_in": max_fan_in,
            "avg_fan_in": round(avg_fan_in, 2),
            "max_fan_out": max_fan_out,
            "avg_fan_out": round(avg_fan_out, 2),
        }

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Return empty metrics result when inputs are invalid or graphs are empty.

        Returns:
            Dictionary with all metrics set to 0
        """
        return create_empty_metrics_result(
            ["max_fan_in", "avg_fan_in", "max_fan_out", "avg_fan_out"]
        )
