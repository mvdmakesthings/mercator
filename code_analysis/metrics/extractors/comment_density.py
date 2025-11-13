"""
Comment Density Metrics Extractor.

Measures the ratio of comment lines to total lines of code, expressed as a percentage.

A higher comment density indicates better code documentation, which aids maintainability
and knowledge transfer. However, excessive or outdated comments can also become a
maintenance burden. This metric helps engineers balance code clarity and documentation quality.

Recommended thresholds:
- 20-40%: Well-documented, maintainable code
- 15-20% or 40-45%: Acceptable, monitor for quality
- 10-15% or 45-50%: Consider reviewing documentation practices
- <10% or >50%: Under-documented or over-commented

Comment density is calculated as:
    (comment_lines / total_lines) * 100

This extractor leverages the LocExtractor's already-calculated comment and line counts
for accurate, language-aware comment detection.
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import (
    validate_context,
    safe_divide,
)
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class CommentDensityExtractor:
    """
    Extracts comment density metrics from code.

    Calculates the percentage of code lines that are comments, providing
    insight into documentation coverage and maintainability.

    Metrics calculated:
    - comment_density: Percentage of lines that are comments (0-100)

    Dependencies:
    - LocExtractor: Provides comment_lines and total_lines counts
    """

    name = "comment_density"
    depends_on: List[str] = ["loc"]  # Requires LocExtractor

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate comment density as a percentage.

        Uses comment_lines and total_lines from LocExtractor (provided via context)
        to calculate the ratio of comments to total code.

        Args:
            code: Source code string (not used - relies on context)
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing metrics from dependencies

        Returns:
            Dictionary containing:
            - comment_density: Percentage of lines that are comments (0-100)
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Validate context - if invalid, return 0
        if not validate_context(context):
            return {"comment_density": 0.0}

        # After validation, context is guaranteed to be non-None
        assert context is not None, "Context should not be None after validation"

        # Get comment_lines and total_lines from LocExtractor via context
        comment_lines = context.get("comment_lines", 0)
        total_lines = context.get("total_lines", 0)

        # Calculate percentage using safe_divide to handle zero total_lines
        comment_density = safe_divide(comment_lines, total_lines) * 100

        return {
            "comment_density": round(comment_density, 2),
        }
