"""
API Surface Area Metrics Extractor.

Measures the number of public methods, fields, and properties exposed by each class.

A large API surface area can increase the complexity of a class, making it harder to test,
maintain, and refactor. It also increases the potential for misuse by clients and can
make the codebase more fragile to change. Keeping the API surface minimal and intentional
is a key principle of good software design.

Recommended thresholds (per class):
- 0-10: Well-focused, minimal API
- 10-15: Acceptable, monitor for growth
- 15-25: Consider refactoring into smaller interfaces
- 25+: High priority for API reduction

API surface includes:
- Public methods (excluding constructors)
- Public fields
- Public properties

This metric helps identify classes that expose too much internal state or provide
too many entry points, both of which can lead to tight coupling and maintenance issues.
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class APISurfaceExtractor:
    """
    Extracts API surface area metrics from code.

    Calculates the number of public API members (methods, fields, properties)
    for each class, providing insight into class complexity and coupling risk.

    Metrics calculated:
    - total_api_surface_area: Total public members across all classes
    - api_surface_area_per_class: Dict mapping class names to their public member counts

    Dependencies:
    - None (uses ClassInfo from analyzers)
    """

    name = "api_surface"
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
        Calculate API surface area metrics.

        Counts public methods, fields, and properties for each class using
        the access modifier information already extracted by language analyzers.

        Args:
            code: Source code string (not used)
            classes: Extracted class information with methods and fields
            functions: Extracted function information (not used - only class methods count)
            ast_root: Tree-sitter AST root node (not used)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - total_api_surface_area: Total public members across all classes
            - api_surface_area_per_class: Dict mapping class names to public member counts
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        api_surface_per_class: Dict[str, int] = {}
        total_api_surface = 0

        for cls in classes:
            public_count = 0

            # Count public methods (excluding constructors)
            for method in cls.methods:
                if self._is_public(method.access) and not self._is_constructor(
                    method.name, cls.name
                ):
                    public_count += 1

            # Count public fields (including properties)
            if cls.fields:
                for field in cls.fields:
                    if self._is_public(field.access):
                        public_count += 1

            # Only add classes with at least one public member
            if public_count > 0:
                api_surface_per_class[cls.name] = public_count
                total_api_surface += public_count

        return {
            "total_api_surface_area": total_api_surface,
            "api_surface_area_per_class": api_surface_per_class,
        }

    def _is_public(self, access: Optional[str]) -> bool:
        """
        Check if an access modifier indicates public visibility.

        Handles various language conventions:
        - C#/Java: "public" keyword
        - Python: no leading underscore (default is public)
        - JavaScript/TypeScript: "public" or no modifier (default is public)

        Args:
            access: Access modifier string from FunctionInfo/FieldInfo

        Returns:
            True if the member is public, False otherwise
        """
        if access is None:
            # In some languages (Python, JS), no access modifier means public
            # However, analyzers should set this explicitly, so None typically means unknown
            return False

        access_lower = access.lower()

        # Explicit public
        if access_lower == "public":
            return True

        # Python convention: no leading underscore
        if access_lower == "":
            return True

        # Anything else (private, protected, internal, etc.) is not public
        return False

    def _is_constructor(self, method_name: str, class_name: str) -> bool:
        """
        Check if a method is a constructor.

        Different languages have different constructor conventions:
        - C#/Java: Constructor name matches class name
        - Python: __init__
        - JavaScript/TypeScript: constructor
        - Ruby: initialize

        Args:
            method_name: Name of the method
            class_name: Name of the containing class

        Returns:
            True if the method is a constructor, False otherwise
        """
        # C#/Java: constructor name matches class name
        if method_name == class_name:
            return True

        # Python
        if method_name == "__init__":
            return True

        # JavaScript/TypeScript
        if method_name == "constructor":
            return True

        # Ruby
        if method_name == "initialize":
            return True

        return False
