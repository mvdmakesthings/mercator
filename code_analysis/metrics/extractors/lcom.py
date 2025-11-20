"""
LCOM (Lack of Cohesion of Methods) Metrics Extractor.

Calculates the Lack of Cohesion of Methods metric, which measures how related
the methods in a class are to each other based on shared field usage.

LCOM measures class cohesion by analyzing which methods access which fields:
- High LCOM values indicate low cohesion (methods are independent)
- Low LCOM values indicate high cohesion (methods work together)

LCOM Calculation (Chidamber & Kemerer, 1994):
    For each pair of methods in a class:
    - P = number of method pairs that share NO fields
    - Q = number of method pairs that share at least ONE field
    - LCOM = max(P - Q, 0)

Interpretation:
- LCOM = 0: High cohesion (good) - all methods share fields
- LCOM > 0: Low cohesion - some methods don't share fields
- High LCOM suggests the class may be doing too many unrelated things

Example:
    class Customer:
        name: str
        age: int

        def get_name(self):      # Uses: name
            return self.name

        def set_name(self, n):   # Uses: name
            self.name = n

        def get_age(self):       # Uses: age
            return self.age

    Method pairs:
    - (get_name, set_name): Share 'name' field -> Q += 1
    - (get_name, get_age): Share NO fields -> P += 1
    - (set_name, get_age): Share NO fields -> P += 1

    LCOM = max(P - Q, 0) = max(2 - 1, 0) = 1

Recommended thresholds:
- 0: Highly cohesive (ideal)
- 1-5: Acceptable cohesion
- 6-10: Consider refactoring
- 10+: Poor cohesion, likely needs splitting

Note: LCOM can only be calculated for classes with methods and fields.
Classes with 0-1 methods always have LCOM = 0.
"""

from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import safe_divide
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class LCOMExtractor:
    """
    Extracts LCOM (Lack of Cohesion of Methods) metrics from code.

    Calculates cohesion at the class level by analyzing field usage patterns
    across methods within each class.

    Metrics calculated:
    - lcom_per_class: Dict mapping class name to LCOM value
    - max_lcom: Highest LCOM value across all classes
    - avg_lcom: Average LCOM value across all classes
    """

    name = "lcom"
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
        Calculate LCOM metrics for each class.

        Uses the already-extracted class and method information to calculate
        LCOM for each class, avoiding duplicate parsing.

        Args:
            code: Source code string (used for field reference checking)
            classes: Extracted class information
            functions: Extracted function information (not used for LCOM)
            ast_root: Optional AST root node (not used)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_lcom: Maximum LCOM across all classes
            - avg_lcom: Average LCOM across all classes
            - lcom_per_class: Dict of class name -> LCOM value
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        lcom_per_class: Dict[str, int] = {}
        all_lcom_values: List[int] = []

        for cls in classes:
            # Skip classes where LCOM doesn't make sense:
            # 1. Ruby modules (no instance state)
            # 2. Classes with only static methods (no instance state)
            if self._should_skip_lcom(cls):
                continue

            lcom = self._calculate_class_lcom(cls, code)
            lcom_per_class[cls.name] = lcom
            all_lcom_values.append(lcom)

        # Calculate aggregates
        if all_lcom_values:
            max_lcom = max(all_lcom_values)
            avg_lcom = safe_divide(sum(all_lcom_values), len(all_lcom_values))
        else:
            max_lcom = 0
            avg_lcom = 0.0

        return {
            "max_lcom": max_lcom,
            "avg_lcom": round(avg_lcom, 2),
            "lcom_per_class": lcom_per_class,
        }

    def _should_skip_lcom(self, cls: ClassInfo) -> bool:
        """
        Determine if LCOM calculation should be skipped for a class.

        LCOM measures instance-level cohesion based on field usage. It doesn't
        make sense for:
        - Ruby modules (which don't have instances)
        - Classes with only static methods (no instance state)

        Args:
            cls: ClassInfo object to evaluate

        Returns:
            True if LCOM should be skipped, False otherwise
        """
        # Skip Ruby modules (they don't have instance state)
        if cls.kind == "module":
            return True

        # Skip classes with only static methods
        # If all methods are static, there's no instance cohesion to measure
        if cls.methods:
            all_static = all(method.is_static for method in cls.methods)
            if all_static:
                return True

        return False

    def _calculate_class_lcom(self, cls: ClassInfo, code: str) -> int:
        """
        Calculate LCOM for a single class.

        LCOM = max(P - Q, 0) where:
        - P = number of method pairs sharing no fields
        - Q = number of method pairs sharing at least one field

        Args:
            cls: ClassInfo object containing methods and fields
            code: Source code (used for field usage analysis)

        Returns:
            LCOM value (0 or positive integer)
        """
        methods = cls.methods
        fields = cls.fields or []

        # LCOM requires at least 2 methods to compare
        if len(methods) <= 1:
            return 0

        # LCOM requires fields to measure cohesion
        if not fields:
            return 0

        # Build set of field names for quick lookup
        field_names = {field.name for field in fields}

        # For each method, determine which fields it accesses
        method_fields = self._get_method_field_usage(methods, field_names, code)

        # Count pairs of methods that do/don't share fields
        p_disjoint = 0  # Pairs sharing NO fields
        q_intersect = 0  # Pairs sharing at least ONE field

        n = len(methods)
        for i in range(n):
            for j in range(i + 1, n):
                if method_fields[i].isdisjoint(method_fields[j]):
                    p_disjoint += 1
                else:
                    q_intersect += 1

        # LCOM = max(P - Q, 0)
        lcom = max(0, p_disjoint - q_intersect)
        return lcom

    def _get_method_field_usage(
        self,
        methods: List[FunctionInfo],
        field_names: Set[str],
        code: str,
    ) -> List[Set[str]]:
        """
        Determine which fields each method accesses.

        This is a heuristic-based approach that searches for field name
        occurrences in the source code. More sophisticated approaches
        would use AST traversal or data flow analysis.

        Args:
            methods: List of methods to analyze
            field_names: Set of field names in the class
            code: Source code string

        Returns:
            List of sets, where each set contains field names accessed by
            the corresponding method
        """
        method_fields: List[Set[str]] = []

        for method in methods:
            # Try to extract method body from code
            # This is a simple heuristic - look for field references
            method_body = self._extract_method_body(method, code)

            used_fields: Set[str] = set()
            for field_name in field_names:
                # Check if field name appears in method body
                # Use word boundary matching to avoid partial matches
                if self._field_referenced_in_code(field_name, method_body):
                    used_fields.add(field_name)

            method_fields.append(used_fields)

        return method_fields

    def _extract_method_body(self, method: FunctionInfo, code: str) -> str:
        """
        Extract the body of a method from source code.

        This is a simple heuristic that looks for the method signature
        and extracts code following it. For more accuracy, AST traversal
        would be used.

        Args:
            method: FunctionInfo object
            code: Source code string

        Returns:
            Method body as string (or empty string if not found)
        """
        # Simple approach: look for method name in code
        # In practice, we'd use AST node positions or line numbers
        # from the FunctionInfo if available

        # For now, return the full code to search for field references
        # This is conservative and may overestimate field usage
        return code

    def _field_referenced_in_code(self, field_name: str, code: str) -> bool:
        """
        Check if a field name is referenced in code.

        Uses simple pattern matching to detect field references.
        Looks for common patterns like:
        - self.field_name (Python)
        - this.field_name (Java/C#/JS)
        - .field_name (member access)
        - field_name (direct reference in assignment/return)

        Args:
            field_name: Name of the field to search for
            code: Code string to search in

        Returns:
            True if field appears to be referenced, False otherwise
        """
        import re

        # Pattern to match field references
        # Priority order: more specific patterns first to avoid false positives
        patterns = [
            rf'\bself\.{re.escape(field_name)}\b',  # Python: self.field
            rf'\bthis\.{re.escape(field_name)}\b',  # Java/C#/JS: this.field
        ]

        for pattern in patterns:
            if re.search(pattern, code):
                return True

        # Check for direct field reference only in specific contexts
        # Look for: return field, field =, field++, field--, etc.
        # But avoid matching "fieldName" when looking for "field"
        direct_patterns = [
            rf'\breturn\s+{re.escape(field_name)}\b',     # return field
            rf'\b{re.escape(field_name)}\s*=',             # field =
            rf'\b{re.escape(field_name)}\s*\+\+',          # field++
            rf'\b{re.escape(field_name)}\s*--',            # field--
            rf'\b{re.escape(field_name)}\s*[+\-*/]=',      # field += etc
            rf'[=+\-*/]\s*{re.escape(field_name)}\b',      # = field (in expression)
            rf'\({re.escape(field_name)}\)',               # (field) in parens
            rf'\[{re.escape(field_name)}\]',               # [field] in brackets
        ]

        for pattern in direct_patterns:
            if re.search(pattern, code):
                return True

        return False
