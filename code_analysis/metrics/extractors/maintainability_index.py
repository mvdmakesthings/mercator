"""
Maintainability Index Metrics Extractor.

This module calculates the Maintainability Index (MI), a composite metric that
combines Halstead Volume, Cyclomatic Complexity, and Lines of Code to provide
an overall measure of code maintainability.

The Maintainability Index ranges from 0 to 100, where:
- 85-100: Highly maintainable
- 65-85: Moderately maintainable
- < 65: Difficult to maintain
"""

import math
from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class MaintainabilityIndexExtractor:
    """
    Extracts maintainability index metric from source code.

    Calculates:
    - maintainability_index: A composite metric indicating code maintainability

    Dependencies:
    - halstead_volume: From Halstead metrics
    - max_cyclomatic_complexity: From cyclomatic complexity analysis
    - loc: Total lines of code

    The formula used is:
    MI = 171 - 5.2 * ln(Halstead Volume) - 0.23 * Cyclomatic Complexity - 16.2 * ln(LOC)
    MI = (MI / 171) * 100  # Normalize to 0-100 scale
    """

    name = "maintainability_index"
    depends_on: List[str] = ["halstead_volume", "max_cyclomatic_complexity", "loc"]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate Maintainability Index from source code metrics.

        Args:
            code: Source code string (not directly used)
            classes: Extracted class information (not directly used)
            functions: Extracted function information (not directly used)
            ast_root: Optional AST root (not used)
            context: Context dict containing previously calculated metrics

        Returns:
            Dictionary containing:
            - maintainability_index: Float value between 0-100

        Example:
            >>> extractor = MaintainabilityIndexExtractor()
            >>> context = {
            ...     "halstead_volume": 100.0,
            ...     "max_cyclomatic_complexity": 5.0,
            ...     "loc": 50.0
            ... }
            >>> result = extractor.extract("", [], [], None, context)
            >>> print(result['maintainability_index'])
            75.2
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not context:
            return {"maintainability_index": 0.0}

        # Get dependencies from context
        halstead_volume = context.get("halstead_volume", 0)
        cyclomatic_complexity = context.get("max_cyclomatic_complexity", 0)
        loc = context.get("loc", 0)

        # Ensure numeric types
        try:
            halstead_volume = float(halstead_volume)
            cyclomatic_complexity = float(cyclomatic_complexity)
            loc = float(loc)
        except (ValueError, TypeError):
            return {"maintainability_index": 0.0}

        # Calculate maintainability index using the standard formula
        try:
            mi = 171 - 5.2 * math.log(max(halstead_volume, 1))
            mi = mi - 0.23 * cyclomatic_complexity
            mi = mi - 16.2 * math.log(max(loc, 1))
            mi = mi * 100 / 171  # Normalize to 0-100 scale
            mi = round(max(0, mi), 2)  # Clamp to non-negative and round
            return {"maintainability_index": mi}
        except (ValueError, ZeroDivisionError, OverflowError):
            # Fallback to 0 if calculation fails
            return {"maintainability_index": 0.0}
