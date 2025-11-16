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

        # Collect all documentable items
        all_items = self._collect_documentable_items(classes, functions)

        # Calculate documentation metrics
        return self._calculate_documentation_metrics(all_items)

    def _collect_documentable_items(
        self, classes: List[ClassInfo], functions: List[FunctionInfo]
    ) -> List[Dict[str, Any]]:
        """
        Collect all documentable items (classes, methods, functions) with metadata.

        Args:
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            List of dictionaries containing item metadata:
            - type: "class", "method", or "function"
            - doc: Documentation object or None
            - access: Access modifier (public, private, etc.)
            - has_params: Whether item has parameters
            - has_return: Whether item has return type
            - return_type: Return type string or None
        """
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
                    "has_params": bool(method.parameters and len(method.parameters) > 0),
                    "has_return": method.return_type is not None,
                    "return_type": method.return_type,
                })

        # Add top-level functions
        for func in functions:
            all_items.append({
                "type": "function",
                "doc": func.doc,
                "access": func.access,
                "has_params": bool(func.parameters and len(func.parameters) > 0),
                "has_return": func.return_type is not None,
                "return_type": func.return_type,
            })

        return all_items

    def _calculate_documentation_metrics(
        self, all_items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate documentation coverage and completeness metrics.

        Args:
            all_items: List of documentable items with metadata

        Returns:
            Dictionary with documentation metrics:
            - documentation_coverage: Percentage with docs (0-100)
            - documentation_completeness: Percentage with complete docs (0-100)
            - undocumented_items: Count without documentation
            - documented_items: Count with documentation
            - total_items: Total count of items
            - undocumented_public_items: Public items without docs
        """
        total_items = len(all_items)
        documented_items = sum(1 for item in all_items if item["doc"] is not None)
        undocumented_items = total_items - documented_items

        # Count undocumented public items (not private/internal)
        undocumented_public_items = sum(
            1 for item in all_items
            if item["doc"] is None and item["access"] not in ["private", "internal"]
        )

        # Calculate completeness - only for documented items with structured docs
        complete_docs = sum(
            1 for item in all_items
            if self._is_documentation_complete(item)
        )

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

    def _is_documentation_complete(self, item: Dict[str, Any]) -> bool:
        """
        Check if an item has complete structured documentation.

        Args:
            item: Dictionary containing item metadata and documentation

        Returns:
            True if documentation is complete, False otherwise

        Completeness criteria:
        - Must have documentation
        - Must be StructuredDocumentation (not just a simple string)
        - For classes: structured doc is sufficient
        - For functions/methods: must document parameters and return values
        """
        if item["doc"] is None:
            return False

        # Check if documentation is structured
        if not isinstance(item["doc"], StructuredDocumentation):
            return False

        # For classes, structured doc is considered complete
        if item["type"] == "class":
            return True

        # For functions/methods, check if parameters and returns are documented
        structured_doc = item["doc"]

        # If function has parameters, check if they're documented
        if item["has_params"] and not structured_doc.parameters:
            return False

        # If function has return type, check if it's documented
        # Exception: void/None returns don't require documentation
        if (
            item["has_return"]
            and item["return_type"] not in ["None", "void"]
            and structured_doc.returns is None
        ):
            return False

        return True
