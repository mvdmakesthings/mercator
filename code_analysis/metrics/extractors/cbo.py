"""
Coupling Between Objects (CBO) Metrics Extractor.

Measures the number of classes to which a given class is coupled. CBO is a key metric
in object-oriented design quality assessment (Chidamber & Kemerer, 1994).

High coupling indicates that a class depends on many other classes, which can:
- Make the class harder to understand, maintain, and test
- Increase the likelihood that changes in one class will affect others
- Reduce modularity and reusability

Recommended thresholds:
- 0-5: Low coupling (good)
- 6-10: Moderate coupling (acceptable)
- 11-15: High coupling (review recommended)
- 16+: Very high coupling (refactoring advised)

This extractor calculates coupling by analyzing:
- Field types (class uses another class as a field)
- Method parameter types (class depends on another class in method signatures)
- Method return types (class produces another class)
- Base classes (inheritance coupling)

Note: This implementation focuses on static type coupling. It does not capture:
- Dynamic method calls (requires call graph analysis)
- Generic type parameters (partially captured)
- Implicit dependencies through reflection or dynamic features
"""

from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import (
    create_empty_metrics_result,
    safe_divide,
)
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class CBOExtractor:
    """
    Extracts Coupling Between Objects (CBO) metrics from code.

    Analyzes class-to-class coupling by examining type references in fields,
    methods, and inheritance hierarchies.

    Metrics calculated:
    - max_cbo: Maximum coupling value across all classes
    - avg_cbo: Average coupling value across all classes
    - cbo_per_class: Dictionary mapping class names to their CBO values

    Dependencies:
    - None (uses extracted ClassInfo from analyzers)
    """

    name = "cbo"
    depends_on: List[str] = []

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate CBO metrics for all classes in the code.

        Args:
            code: Source code string (not used)
            classes: Extracted class information from analyzers
            functions: Extracted function information (not used)
            ast_root: AST root node (not used)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_cbo: Highest coupling value
            - avg_cbo: Average coupling value
            - cbo_per_class: Per-class coupling counts
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not classes:
            return create_empty_metrics_result(["max_cbo", "avg_cbo", "cbo_per_class"])

        # Build set of all class names in this file
        class_names = {cls.name for cls in classes}

        # Calculate coupling for each class
        cbo_per_class: Dict[str, int] = {}

        for cls in classes:
            coupled_classes = self._calculate_class_coupling(cls, class_names)
            cbo_per_class[cls.name] = len(coupled_classes)

        # Calculate aggregates
        cbo_values = list(cbo_per_class.values())
        max_cbo = max(cbo_values) if cbo_values else 0
        avg_cbo = safe_divide(sum(cbo_values), len(cbo_values))

        return {
            "max_cbo": max_cbo,
            "avg_cbo": round(avg_cbo, 2),
            "cbo_per_class": cbo_per_class,
        }

    def _calculate_class_coupling(
        self, cls: ClassInfo, class_names: Set[str]
    ) -> Set[str]:
        """
        Calculate which classes this class is coupled to.

        Args:
            cls: The class to analyze
            class_names: Set of all class names in the file

        Returns:
            Set of class names that this class is coupled to
        """
        coupled_classes: Set[str] = set()

        # 1. Coupling through inheritance (base classes)
        if cls.bases:
            for base in cls.bases:
                # Extract class name from generic types (e.g., "List<T>" -> "List")
                base_name = self._extract_class_name(base)
                if base_name in class_names:
                    coupled_classes.add(base_name)

        # 2. Coupling through fields
        if cls.fields:
            for field in cls.fields:
                if field.type:
                    type_name = self._extract_class_name(field.type)
                    if type_name in class_names:
                        coupled_classes.add(type_name)

        # 3. Coupling through methods
        for method in cls.methods:
            # Check return type
            if method.return_type:
                return_type_name = self._extract_class_name(method.return_type)
                if return_type_name in class_names:
                    coupled_classes.add(return_type_name)

            # Check parameter types
            if method.parameters:
                for param in method.parameters:
                    if param.type:
                        param_type_name = self._extract_class_name(param.type)
                        if param_type_name in class_names:
                            coupled_classes.add(param_type_name)

        # Exclude self-references (a class is not coupled to itself)
        coupled_classes.discard(cls.name)

        return coupled_classes

    def _extract_class_name(self, type_string: str) -> str:
        """
        Extract the primary class name from a type string.

        Handles generic types, arrays, nullables, and other type annotations.

        Examples:
            "List<T>" -> "List"
            "Dictionary<string, int>" -> "Dictionary"
            "int[]" -> "int"
            "Person?" -> "Person"
            "System.Collections.Generic.List<T>" -> "List"

        Args:
            type_string: Type annotation string

        Returns:
            Extracted class name
        """
        if not type_string:
            return ""

        # Remove common generic/array/nullable markers
        type_string = type_string.strip()

        # Handle fully qualified names (take last part after final dot)
        if "." in type_string:
            type_string = type_string.split(".")[-1]

        # Remove generic parameters
        if "<" in type_string:
            type_string = type_string.split("<")[0]

        # Remove array brackets
        if "[" in type_string:
            type_string = type_string.split("[")[0]

        # Remove nullable marker
        if "?" in type_string:
            type_string = type_string.replace("?", "")

        return type_string.strip()
