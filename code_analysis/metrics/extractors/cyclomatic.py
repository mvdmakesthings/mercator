"""
Cyclomatic Complexity Metrics Extractor.

Calculates the cyclomatic complexity of methods and functions, which measures
the number of linearly independent paths through code.

Cyclomatic complexity is calculated as:
    CC = 1 + number of decision points

Decision points include:
- if, elif, else statements
- for, while loops
- case/switch statements
- catch/except blocks
- Ternary operators (? :)
- Boolean operators (&&, ||, and, or)

Higher complexity indicates more possible execution paths, which:
- Increases testing difficulty
- Increases the likelihood of bugs
- Makes code harder to understand and maintain

Recommended thresholds:
- 1-10: Simple, easy to test
- 11-20: More complex, moderate risk
- 21-50: Complex, high risk
- 50+: Untestable, very high risk
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo


class CyclomaticComplexityExtractor:
    """
    Extracts cyclomatic complexity metrics from code.

    Calculates complexity at the method level and aggregates to
    class and file levels.

    Metrics calculated:
    - cyclomatic_complexity_per_method: Dict mapping method name to complexity
    - cyclomatic_complexity_per_class: Dict mapping class name to total complexity
    - max_cyclomatic_complexity: Highest method complexity
    - avg_cyclomatic_complexity: Average method complexity
    """

    name = "cyclomatic_complexity"
    depends_on: List[str] = []

    # Decision point keywords by language
    DECISION_KEYWORDS = {
        "if",
        "elif",
        "else",
        "for",
        "while",
        "case",
        "catch",
        "except",
        "when",
        "unless",
        "until",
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
        Calculate cyclomatic complexity metrics.

        Uses the already-extracted function information to calculate
        complexity for each method, avoiding duplicate parsing.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Optional AST root node
            context: Optional context dict

        Returns:
            Dictionary containing:
            - max_cyclomatic_complexity: Maximum complexity across all methods
            - avg_cyclomatic_complexity: Average complexity across all methods
            - cyclomatic_complexity_per_class: Dict of class -> total complexity
            - cyclomatic_complexity_per_method: Dict of method -> complexity
        """
        per_method: Dict[str, int] = {}
        per_class: Dict[str, int] = {}
        all_complexities: List[int] = []

        # Calculate complexity for standalone functions
        for func in functions:
            complexity = self._get_function_complexity(func)
            per_method[func.name] = complexity
            all_complexities.append(complexity)

        # Calculate complexity for class methods
        for cls in classes:
            class_total = 0

            for method in cls.methods:
                complexity = self._get_function_complexity(method)
                method_key = f"{cls.name}.{method.name}"
                per_method[method_key] = complexity
                class_total += complexity
                all_complexities.append(complexity)

            per_class[cls.name] = class_total

        # Calculate aggregates
        if all_complexities:
            max_complexity = max(all_complexities)
            avg_complexity = sum(all_complexities) / len(all_complexities)
        else:
            max_complexity = 0
            avg_complexity = 0.0

        return {
            "max_cyclomatic_complexity": max_complexity,
            "avg_cyclomatic_complexity": round(avg_complexity, 2),
            "cyclomatic_complexity_per_class": per_class,
            "cyclomatic_complexity_per_method": per_method,
        }

    def _get_function_complexity(self, func: FunctionInfo) -> int:
        """
        Get cyclomatic complexity from function metrics.

        If the function already has complexity calculated (from AST analysis),
        use that. Otherwise, fall back to signature-based estimation.

        Args:
            func: FunctionInfo object

        Returns:
            Cyclomatic complexity value
        """
        # Check if complexity already calculated during analysis
        if func.metrics and "cyclomatic_complexity" in func.metrics:
            return int(func.metrics["cyclomatic_complexity"])

        # Fallback: estimate from signature
        # (Base complexity of 1 for any function)
        return 1

    def _calculate_complexity_from_ast(
        self, node: Any, ast_type: str
    ) -> int:
        """
        Calculate cyclomatic complexity by traversing AST.

        This is a backup method when complexity isn't pre-calculated.

        Args:
            node: AST node to analyze
            ast_type: Type of AST (from Tree-sitter)

        Returns:
            Cyclomatic complexity
        """
        # Base complexity
        complexity = 1

        # This would traverse the AST and count decision points
        # For now, returning base complexity
        # (Full implementation would use Tree-sitter node traversal)

        return complexity

    def _count_decision_points_in_code(self, code_snippet: str) -> int:
        """
        Count decision points in a code snippet using pattern matching.

        This is a fallback when AST analysis isn't available.

        Args:
            code_snippet: Code to analyze

        Returns:
            Number of decision points
        """
        count = 0

        # Count keyword decision points
        for keyword in self.DECISION_KEYWORDS:
            # Use word boundary matching to avoid partial matches
            import re

            pattern = r"\b" + keyword + r"\b"
            count += len(re.findall(pattern, code_snippet))

        # Count boolean operators
        count += code_snippet.count("&&")
        count += code_snippet.count("||")
        count += code_snippet.count(" and ")
        count += code_snippet.count(" or ")

        # Count ternary operators
        count += code_snippet.count("?")

        return count
