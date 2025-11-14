"""
Type Safety Coverage Metrics Extractor.

Calculates type coverage metrics by analyzing type hints and annotations
across parameters and return values in functions and methods.

Type safety metrics measure how much of a codebase is statically typed,
which provides:
- Earlier bug detection through static analysis
- Better IDE autocomplete and tooling support
- Improved code documentation through explicit types
- Safer refactoring with type checker validation

Language-specific behavior:
- Python: Detects type hints (PEP 484) and distinguishes implicit None from explicit Any
- TypeScript/JavaScript: Detects TypeScript type annotations and any/unknown usage
- C#: Always reports 100% coverage (statically typed language)
- Ruby: Detects YARD type annotations in documentation

Metrics calculated:
- type_coverage_params: Percentage of parameters with type hints
- type_coverage_returns: Percentage of functions with return type annotations
- type_coverage_overall: Average of parameter and return coverage
- any_type_usage: Count of Any/any/unknown type usage (escape hatches)
- type_coverage_per_function: Per-function type coverage details

Recommended thresholds for gradual typing (Python, TypeScript):
- 80-100%: Excellent type safety
- 60-80%: Good coverage, some gaps
- 40-60%: Moderate coverage, many untyped areas
- <40%: Poor coverage, limited static analysis benefits
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo, MethodParameter
from code_analysis.utils.extractor_helpers import safe_divide, create_empty_metrics_result


class TypeSafetyExtractor:
    """
    Extracts type safety coverage metrics from code.

    Analyzes type hints on parameters and return values across all
    functions and methods to calculate coverage percentages.

    Metrics calculated:
    - type_coverage_params: % of parameters with type annotations
    - type_coverage_returns: % of functions with return type annotations
    - type_coverage_overall: Average of param and return coverage
    - typed_parameters: Count of typed parameters
    - total_parameters: Total parameter count
    - typed_returns: Count of functions with return types
    - total_returns: Total function count (excluding constructors)
    - any_type_usage: Count of Any/any/unknown usage
    - type_coverage_per_function: Dict mapping function → coverage %
    """

    name = "type_safety"
    depends_on: List[str] = []

    # Constructor/initializer names to skip when counting return types
    CONSTRUCTOR_NAMES = {
        "__init__",  # Python
        "constructor",  # JavaScript/TypeScript
        "initialize",  # Ruby
    }

    # Type strings that indicate "any" type (escape hatches)
    ANY_TYPE_INDICATORS = {
        "Any",  # Python typing.Any
        "any",  # TypeScript any
        "unknown",  # TypeScript unknown
    }

    # Special parameters to exclude from type coverage calculations
    SPECIAL_PARAMS = {
        "self",  # Python instance methods
        "cls",   # Python class methods
        "this",  # JavaScript/TypeScript
        "@",     # Ruby instance variable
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
        Calculate type safety coverage metrics.

        Uses extracted function information to analyze type hints on
        parameters and return values, calculating coverage percentages.

        Args:
            code: Source code string (not used directly)
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Optional AST root node (not used)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - type_coverage_params: % of parameters with type hints
            - type_coverage_returns: % of functions with return types
            - type_coverage_overall: Average coverage
            - typed_parameters: Count of typed parameters
            - total_parameters: Total parameter count
            - typed_returns: Count of functions with return types
            - total_returns: Total function count
            - any_type_usage: Count of Any/any/unknown usage
            - type_coverage_per_function: Dict of function → coverage %
        """
        # Handle empty inputs
        if not functions and not classes:
            return create_empty_metrics_result([
                "type_coverage_params",
                "type_coverage_returns",
                "type_coverage_overall",
                "typed_parameters",
                "total_parameters",
                "typed_returns",
                "total_returns",
                "any_type_usage",
                "type_coverage_per_function",
            ])

        # Collect all functions (standalone + class methods)
        all_functions = self._collect_all_functions(functions, classes)

        if not all_functions:
            return create_empty_metrics_result([
                "type_coverage_params",
                "type_coverage_returns",
                "type_coverage_overall",
                "typed_parameters",
                "total_parameters",
                "typed_returns",
                "total_returns",
                "any_type_usage",
                "type_coverage_per_function",
            ])

        # Detect language from type hints
        language = self._detect_language(all_functions)

        # C# is fully statically typed
        if language == "csharp":
            return self._create_full_coverage_result(all_functions)

        # Calculate type coverage metrics
        return self._calculate_type_coverage(all_functions, language)

    def _collect_all_functions(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo]
    ) -> List[tuple[str, FunctionInfo]]:
        """
        Collect all functions with their qualified names.

        Args:
            functions: Standalone functions
            classes: Classes with methods

        Returns:
            List of (qualified_name, FunctionInfo) tuples
        """
        all_functions = []

        # Add standalone functions
        for func in functions:
            all_functions.append((func.name, func))

        # Add class methods
        for cls in classes:
            for method in cls.methods:
                qualified_name = f"{cls.name}.{method.name}"
                all_functions.append((qualified_name, method))

        return all_functions

    def _detect_language(self, functions: List[tuple[str, FunctionInfo]]) -> str:
        """
        Detect programming language from function signatures.

        Uses heuristics based on type syntax and naming conventions.

        Args:
            functions: List of (name, FunctionInfo) tuples

        Returns:
            Language identifier: "python", "typescript", "javascript", "csharp", "ruby"
        """
        if not functions:
            return "unknown"

        # Check first few functions for language indicators
        sample_size = min(5, len(functions))
        for _, func in functions[:sample_size]:
            # Check for Python-specific indicators first (higher priority)
            if func.name == "__init__":
                return "python"

            # Python-specific type hints
            if func.parameters:
                for param in func.parameters:
                    if param.type and any(
                        py_type in (param.type or "")
                        for py_type in ["Optional", "Union", "List", "Dict", "Tuple", "Any"]
                    ):
                        return "python"

            # Python-specific signatures (def keyword)
            if func.signature and func.signature.strip().startswith("def "):
                return "python"

            # TypeScript indicators
            if func.parameters:
                for param in func.parameters:
                    if param.type and (":" in func.signature or "=>" in func.signature):
                        # Check for TypeScript-specific syntax
                        if any(
                            ts_type in (param.type or "")
                            for ts_type in ["number", "string", "boolean", "any", "unknown"]
                        ):
                            return "typescript"

            # C# indicators (checked after Python to avoid false positives)
            if func.return_type and any(
                indicator in func.return_type
                for indicator in ["void", "List<", "IEnumerable"]
            ):
                return "csharp"

        # Default to Python (most common gradual typing language)
        return "python"

    def _create_full_coverage_result(
        self,
        functions: List[tuple[str, FunctionInfo]]
    ) -> Dict[str, Any]:
        """
        Create result for fully statically-typed languages (C#, Java, etc).

        Args:
            functions: List of (name, FunctionInfo) tuples

        Returns:
            Metrics dict with 100% coverage
        """
        total_params = 0
        total_funcs = 0
        per_function = {}

        for name, func in functions:
            # Count parameters (filter out special params)
            if func.parameters:
                regular_params = [p for p in func.parameters if p.name not in self.SPECIAL_PARAMS]
                total_params += len(regular_params)

            # Count functions (skip constructors)
            if func.name not in self.CONSTRUCTOR_NAMES:
                total_funcs += 1

            # Per-function coverage (100%)
            per_function[name] = 100.0

        return {
            "type_coverage_params": 100.0,
            "type_coverage_returns": 100.0,
            "type_coverage_overall": 100.0,
            "typed_parameters": total_params,
            "total_parameters": total_params,
            "typed_returns": total_funcs,
            "total_returns": total_funcs,
            "any_type_usage": 0,
            "type_coverage_per_function": per_function,
        }

    def _calculate_type_coverage(
        self,
        functions: List[tuple[str, FunctionInfo]],
        language: str
    ) -> Dict[str, Any]:
        """
        Calculate type coverage for gradual typing languages.

        Args:
            functions: List of (name, FunctionInfo) tuples
            language: Detected language identifier

        Returns:
            Metrics dictionary with coverage percentages
        """
        typed_params = 0
        total_params = 0
        typed_returns = 0
        total_returns = 0
        any_usage = 0
        per_function = {}

        for name, func in functions:
            func_typed_params = 0
            func_total_params = 0

            # Analyze parameters (filter out special params)
            if func.parameters:
                for param in func.parameters:
                    # Skip special parameters (self, cls, this, @)
                    if param.name in self.SPECIAL_PARAMS:
                        continue

                    total_params += 1
                    func_total_params += 1

                    if self._is_typed_parameter(param, language):
                        typed_params += 1
                        func_typed_params += 1

                        # Check for Any usage
                        if self._is_any_type(param.type, language):
                            any_usage += 1

            # Analyze return type (skip constructors)
            if func.name not in self.CONSTRUCTOR_NAMES:
                total_returns += 1
                func_has_return_type = self._has_return_type(func, language)

                if func_has_return_type:
                    typed_returns += 1

                    # Check for Any usage in return type
                    if self._is_any_type(func.return_type, language):
                        any_usage += 1

                # Calculate per-function coverage
                func_coverage = self._calculate_function_coverage(
                    func_typed_params,
                    func_total_params,
                    func_has_return_type,
                    func.name not in self.CONSTRUCTOR_NAMES
                )
                per_function[name] = func_coverage

        # Calculate aggregate coverage
        param_coverage = round(safe_divide(typed_params * 100, total_params), 2)
        return_coverage = round(safe_divide(typed_returns * 100, total_returns), 2)
        overall_coverage = round((param_coverage + return_coverage) / 2, 2) if total_returns > 0 else param_coverage

        return {
            "type_coverage_params": param_coverage,
            "type_coverage_returns": return_coverage,
            "type_coverage_overall": overall_coverage,
            "typed_parameters": typed_params,
            "total_parameters": total_params,
            "typed_returns": typed_returns,
            "total_returns": total_returns,
            "any_type_usage": any_usage,
            "type_coverage_per_function": per_function,
        }

    def _is_typed_parameter(self, param: MethodParameter, language: str) -> bool:
        """
        Check if a parameter has a type annotation.

        Args:
            param: MethodParameter object
            language: Programming language

        Returns:
            True if parameter is typed, False otherwise
        """
        # None type means no type hint (implicit Any in mypy)
        if param.type is None:
            return False

        # Empty string also means untyped
        if isinstance(param.type, str) and not param.type.strip():
            return False

        return True

    def _has_return_type(self, func: FunctionInfo, language: str) -> bool:
        """
        Check if a function has a return type annotation.

        Args:
            func: FunctionInfo object
            language: Programming language

        Returns:
            True if function has return type, False otherwise
        """
        # None (Python None object) means no annotation
        if func.return_type is None:
            return False

        # Empty string also means no type
        if isinstance(func.return_type, str) and not func.return_type.strip():
            return False

        # Explicit "None" string is a valid type annotation (typed)
        return True

    def _is_any_type(self, type_str: Optional[str], language: str) -> bool:
        """
        Check if a type string represents an "Any" type (escape hatch).

        Args:
            type_str: Type string to check
            language: Programming language

        Returns:
            True if type is Any/any/unknown, False otherwise
        """
        if not type_str:
            return False

        # Check for Any indicators
        return any(
            indicator in type_str
            for indicator in self.ANY_TYPE_INDICATORS
        )

    def _calculate_function_coverage(
        self,
        typed_params: int,
        total_params: int,
        has_return_type: bool,
        count_return: bool
    ) -> float:
        """
        Calculate type coverage percentage for a single function.

        Coverage is the percentage of typed elements (params + return).

        Args:
            typed_params: Number of typed parameters
            total_params: Total parameter count
            has_return_type: Whether function has return type
            count_return: Whether to count return in coverage

        Returns:
            Coverage percentage (0-100)
        """
        typed_count = typed_params + (1 if has_return_type else 0)
        total_count = total_params + (1 if count_return else 0)

        if total_count == 0:
            return 100.0  # No parameters or return → 100% coverage

        return round(safe_divide(typed_count * 100, total_count), 2)
