"""
Documentation Coverage Metrics Extractor.

Measures documentation coverage and completeness across classes, functions, and methods.

This extractor analyzes whether code elements have documentation and whether that
documentation is complete (includes parameter and return value descriptions when applicable).

Documentation quality metrics help teams:
- Track documentation coverage over time
- Identify undocumented public APIs that need attention
- Measure the quality of documentation (structured vs. basic)
- Enforce documentation standards in code reviews

Key metrics:
- documentation_coverage: Percentage of classes/functions with any documentation
- documentation_completeness: Percentage of documented items with complete structured docs
- undocumented_public_items: Count of public elements without documentation

Completeness is measured by checking for:
- Parameter documentation when function has parameters
- Return value documentation when function has return type
- Structured format (StructuredDocumentation) with rich details
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import (
    ClassInfo,
    FunctionInfo,
    StructuredDocumentation,
)
from code_analysis.utils.extractor_helpers import safe_divide
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class DocumentationExtractor:
    """
    Extracts documentation coverage and completeness metrics from code.

    Analyzes documentation across classes, functions, and methods to provide
    insights into code documentation quality.

    Metrics calculated:
    - documentation_coverage: Percentage of items with documentation (0-100)
    - documentation_completeness: Percentage of documented items with complete docs (0-100)
    - undocumented_items: Count of items without documentation
    - documented_items: Count of items with documentation
    - total_items: Total count of classes + functions
    - undocumented_public_items: Count of public items without documentation

    Dependencies:
    - LocExtractor: Provides baseline line counts for context
    """

    name = "documentation"
    depends_on: List[str] = ["loc"]  # Requires LocExtractor for baseline context

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate documentation metrics from classes and functions.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing metrics from dependencies

        Returns:
            Dictionary containing:
            - documentation_coverage: Percentage of items with docs (0-100)
            - documentation_completeness: Percentage of complete docs (0-100)
            - undocumented_items: Count without documentation
            - documented_items: Count with documentation
            - total_items: Total classes + functions
            - undocumented_public_items: Public items without docs
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Collect all items to analyze (classes + top-level functions + methods)
        all_items = []

        # Add classes
        for cls in classes:
            all_items.append({
                "type": "class",
                "doc": cls.doc,
                "access": cls.access,
                "has_params": False,
                "has_return": False,
                "return_type": None,
            })
            # Add methods from the class
            for method in cls.methods:
                all_items.append({
                    "type": "method",
                    "doc": method.doc,
                    "access": method.access,
                    "has_params": method.parameters and len(method.parameters) > 0,
                    "has_return": method.return_type is not None,
                    "return_type": method.return_type,
                })

        # Add top-level functions
        for func in functions:
            all_items.append({
                "type": "function",
                "doc": func.doc,
                "access": func.access,
                "has_params": func.parameters and len(func.parameters) > 0,
                "has_return": func.return_type is not None,
                "return_type": func.return_type,
            })

        # Calculate metrics
        total_items = len(all_items)
        documented_items = sum(1 for item in all_items if item["doc"] is not None)
        undocumented_items = total_items - documented_items

        # Count undocumented public items (not private/internal)
        undocumented_public_items = sum(
            1 for item in all_items
            if item["doc"] is None and item["access"] not in ["private", "internal"]
        )

        # Calculate completeness - only for documented items with structured docs
        complete_docs = 0
        for item in all_items:
            if item["doc"] is None:
                continue

            # Check if documentation is structured
            if not isinstance(item["doc"], StructuredDocumentation):
                continue

            # For classes, structured doc is considered complete
            if item["type"] == "class":
                complete_docs += 1
                continue

            # For functions/methods, check if parameters and returns are documented
            structured_doc = item["doc"]
            is_complete = True

            # If function has parameters, check if they're documented
            if item["has_params"] and not structured_doc.parameters:
                is_complete = False

            # If function has return type, check if it's documented
            # Exception: void/None returns don't require documentation
            if item["has_return"] and item["return_type"] not in ["None", "void"] and structured_doc.returns is None:
                is_complete = False

            if is_complete:
                complete_docs += 1

        # Calculate percentages
        documentation_coverage = safe_divide(documented_items, total_items) * 100
        documentation_completeness = safe_divide(complete_docs, documented_items) * 100

        return {
            "documentation_coverage": round(documentation_coverage, 2),
            "documentation_completeness": round(documentation_completeness, 2),
            "undocumented_items": undocumented_items,
            "documented_items": documented_items,
            "total_items": total_items,
            "undocumented_public_items": undocumented_public_items,
        }
