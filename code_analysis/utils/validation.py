"""
Input validation utilities for metric extractors and security validation.

This module provides type-safe validation functions for common extractor inputs,
ensuring robust error handling and helpful error messages. It also includes
security validation functions to protect against path traversal attacks and
enforce file size limits.

Best practices applied:
- Explicit type checking with isinstance()
- Clear, actionable error messages
- Separate TypeError and ValueError for different error types
- Detailed context in error messages (parameter names, expected types)
- Validation of both type and semantic correctness
- Path security validation using Path.resolve() and is_relative_to()
- File size enforcement to prevent resource exhaustion
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo


class ValidationError(ValueError):
    """Base validation error for extractor inputs."""

    pass


class PathSecurityError(ValueError):
    """Raised when a path fails security validation."""

    pass


class FileSizeError(ValueError):
    """Raised when a file exceeds the allowed size limit."""

    pass


def validate_code_string(code: Any, param_name: str = "code") -> None:
    """
    Validate that code parameter is a non-None string.

    Args:
        code: The code parameter to validate
        param_name: Name of the parameter for error messages

    Raises:
        TypeError: If code is not a string
        ValidationError: If code is None (even if typed as str)

    Example:
        >>> validate_code_string("def foo(): pass")  # OK
        >>> validate_code_string(None)  # Raises ValidationError
        >>> validate_code_string(123)  # Raises TypeError
    """
    if code is None:
        raise ValidationError(
            f"Parameter '{param_name}' cannot be None. "
            f"Expected a string containing source code."
        )

    if not isinstance(code, str):
        raise TypeError(
            f"Parameter '{param_name}' must be a string, got {type(code).__name__}. "
            f"Expected source code as a string."
        )


def validate_class_list(
    classes: Any, param_name: str = "classes", allow_none: bool = False
) -> None:
    """
    Validate that classes parameter is a list of ClassInfo objects.

    Args:
        classes: The classes parameter to validate
        param_name: Name of the parameter for error messages
        allow_none: Whether to allow None values (default: False)

    Raises:
        TypeError: If classes is not a list or contains non-ClassInfo items
        ValidationError: If classes is None when not allowed

    Example:
        >>> validate_class_list([ClassInfo(...)])  # OK
        >>> validate_class_list([])  # OK (empty list is valid)
        >>> validate_class_list(None)  # Raises ValidationError
        >>> validate_class_list("not a list")  # Raises TypeError
    """
    if classes is None:
        if allow_none:
            return
        raise ValidationError(
            f"Parameter '{param_name}' cannot be None. "
            f"Expected a list of ClassInfo objects (empty list is acceptable)."
        )

    if not isinstance(classes, list):
        raise TypeError(
            f"Parameter '{param_name}' must be a list, got {type(classes).__name__}. "
            f"Expected a list of ClassInfo objects."
        )

    # Validate each element
    for idx, item in enumerate(classes):
        if not isinstance(item, ClassInfo):
            raise TypeError(
                f"Parameter '{param_name}[{idx}]' must be a ClassInfo object, "
                f"got {type(item).__name__}. "
                f"All list elements must be ClassInfo instances."
            )


def validate_function_list(
    functions: Any, param_name: str = "functions", allow_none: bool = False
) -> None:
    """
    Validate that functions parameter is a list of FunctionInfo objects.

    Args:
        functions: The functions parameter to validate
        param_name: Name of the parameter for error messages
        allow_none: Whether to allow None values (default: False)

    Raises:
        TypeError: If functions is not a list or contains non-FunctionInfo items
        ValidationError: If functions is None when not allowed

    Example:
        >>> validate_function_list([FunctionInfo(...)])  # OK
        >>> validate_function_list([])  # OK (empty list is valid)
        >>> validate_function_list(None)  # Raises ValidationError
        >>> validate_function_list({"func": "data"})  # Raises TypeError
    """
    if functions is None:
        if allow_none:
            return
        raise ValidationError(
            f"Parameter '{param_name}' cannot be None. "
            f"Expected a list of FunctionInfo objects (empty list is acceptable)."
        )

    if not isinstance(functions, list):
        raise TypeError(
            f"Parameter '{param_name}' must be a list, got {type(functions).__name__}. "
            f"Expected a list of FunctionInfo objects."
        )

    # Validate each element
    for idx, item in enumerate(functions):
        if not isinstance(item, FunctionInfo):
            raise TypeError(
                f"Parameter '{param_name}[{idx}]' must be a FunctionInfo object, "
                f"got {type(item).__name__}. "
                f"All list elements must be FunctionInfo instances."
            )


def validate_optional_dict(
    data: Any, param_name: str = "context", allow_none: bool = True
) -> None:
    """
    Validate that optional parameter is a dict or None.

    Args:
        data: The data parameter to validate
        param_name: Name of the parameter for error messages
        allow_none: Whether to allow None values (default: True for optional params)

    Raises:
        TypeError: If data is not a dict (and not None when allowed)
        ValidationError: If data is None when not allowed

    Example:
        >>> validate_optional_dict({"key": "value"})  # OK
        >>> validate_optional_dict({})  # OK (empty dict is valid)
        >>> validate_optional_dict(None)  # OK (None is allowed by default)
        >>> validate_optional_dict("not a dict")  # Raises TypeError
        >>> validate_optional_dict(None, allow_none=False)  # Raises ValidationError
    """
    if data is None:
        if allow_none:
            return
        raise ValidationError(
            f"Parameter '{param_name}' cannot be None. Expected a dictionary."
        )

    if not isinstance(data, dict):
        raise TypeError(
            f"Parameter '{param_name}' must be a dict, got {type(data).__name__}. "
            f"Expected a dictionary or None."
        )


def validate_ast_root(
    ast_root: Any, param_name: str = "ast_root", allow_none: bool = True
) -> None:
    """
    Validate that AST root parameter is valid.

    Since AST nodes can be various types depending on the parser,
    we only validate that it's not a basic type that couldn't be an AST node.

    Args:
        ast_root: The AST root parameter to validate
        param_name: Name of the parameter for error messages
        allow_none: Whether to allow None values (default: True)

    Raises:
        TypeError: If ast_root is a primitive type (str, int, float, bool)
        ValidationError: If ast_root is None when not allowed

    Example:
        >>> validate_ast_root(some_tree_sitter_node)  # OK
        >>> validate_ast_root(None)  # OK (None is allowed by default)
        >>> validate_ast_root("not an ast")  # Raises TypeError
    """
    if ast_root is None:
        if allow_none:
            return
        raise ValidationError(
            f"Parameter '{param_name}' cannot be None. Expected an AST root node."
        )

    # Reject obvious non-AST types
    invalid_types = (str, int, float, bool, list, dict, tuple)
    if isinstance(ast_root, invalid_types):
        raise TypeError(
            f"Parameter '{param_name}' appears to be a primitive type "
            f"({type(ast_root).__name__}), not an AST node. "
            f"Expected an AST root node object."
        )


def validate_all_extractor_inputs(
    code: Any,
    classes: Any,
    functions: Any,
    ast_root: Any = None,
    context: Any = None,
) -> None:
    """
    Validate all standard extractor input parameters at once.

    Convenience function to validate all common extractor inputs
    with a single call.

    Args:
        code: Source code string
        classes: List of ClassInfo objects
        functions: List of FunctionInfo objects
        ast_root: Optional AST root node
        context: Optional context dictionary

    Raises:
        TypeError: If any parameter has incorrect type
        ValidationError: If any required parameter is None

    Example:
        >>> validate_all_extractor_inputs(
        ...     code="def foo(): pass",
        ...     classes=[],
        ...     functions=[],
        ...     ast_root=None,
        ...     context=None
        ... )  # OK
    """
    validate_code_string(code, "code")
    validate_class_list(classes, "classes", allow_none=False)
    validate_function_list(functions, "functions", allow_none=False)
    validate_ast_root(ast_root, "ast_root", allow_none=True)
    validate_optional_dict(context, "context", allow_none=True)


# ============================================================================
# Security Validation Functions
# ============================================================================


def validate_path_security(
    path: Path, allowed_base: Optional[Path] = None
) -> Path:
    """
    Validate path for security concerns (traversal attacks).

    This function protects against path traversal attacks by:
    1. Resolving the path to its absolute, canonical form
    2. Checking for null bytes and other invalid characters
    3. Optionally verifying the path is within an allowed base directory

    Args:
        path: Path to validate
        allowed_base: Optional base directory to restrict to. If provided,
                     the path must be within this directory or its subdirectories.

    Returns:
        Resolved absolute path

    Raises:
        PathSecurityError: If path traversal detected or path outside allowed_base
        TypeError: If path is not a Path or string-like object
        FileNotFoundError: If path does not exist (when allowed_base is set)

    Example:
        >>> # Basic path validation
        >>> validate_path_security(Path("./file.txt"))
        PosixPath('/absolute/path/to/file.txt')

        >>> # Validate with base directory restriction
        >>> base = Path("/project/src")
        >>> validate_path_security(Path("../etc/passwd"), base)
        PathSecurityError: Path traversal detected...
    """
    # Type validation
    if not isinstance(path, (str, Path)):
        raise TypeError(f"Path must be a string or Path object, got {type(path)}")

    # Convert to Path object
    path = Path(path)

    # Check for null bytes (common attack vector)
    path_str = str(path)
    if "\x00" in path_str:
        raise PathSecurityError(
            f"Path contains null bytes: {path_str!r}"
        )

    # Resolve to absolute, canonical path
    # This resolves symlinks and removes .. and . components
    try:
        resolved_path = path.resolve()
    except (OSError, RuntimeError) as e:
        raise PathSecurityError(
            f"Failed to resolve path {path}: {e}"
        ) from e

    # If no base directory restriction, just return the resolved path
    if allowed_base is None:
        return resolved_path

    # Validate against allowed base directory
    allowed_base = Path(allowed_base)
    try:
        resolved_base = allowed_base.resolve()
    except (OSError, RuntimeError) as e:
        raise PathSecurityError(
            f"Failed to resolve base directory {allowed_base}: {e}"
        ) from e

    # Check if resolved path is within the allowed base using is_relative_to()
    # This is the recommended approach in Python 3.9+ for security checks
    try:
        # is_relative_to() available in Python 3.9+
        if not resolved_path.is_relative_to(resolved_base):
            raise PathSecurityError(
                f"Path traversal detected: {path} resolves to {resolved_path}, "
                f"which is outside allowed base {resolved_base}"
            )
    except AttributeError:
        # Fallback for Python < 3.9: check if base is in resolved path's parents
        if resolved_base not in resolved_path.parents and resolved_path != resolved_base:
            raise PathSecurityError(
                f"Path traversal detected: {path} resolves to {resolved_path}, "
                f"which is outside allowed base {resolved_base}"
            )

    # Additional check: verify path exists if we're restricting to base
    # This prevents race conditions between validation and actual file access
    if not resolved_path.exists():
        raise FileNotFoundError(
            f"Path does not exist: {resolved_path}"
        )

    return resolved_path


def enforce_file_size_limit(
    filepath: Path, max_size: int = 100 * 1024 * 1024
) -> int:
    """
    Check file size and enforce absolute maximum.

    This function protects against:
    1. Resource exhaustion from attempting to read extremely large files
    2. Denial of service attacks using large file uploads
    3. Out of memory errors from loading huge files

    Args:
        filepath: Path to file
        max_size: Maximum allowed size in bytes (default: 100MB)

    Returns:
        File size in bytes

    Raises:
        FileSizeError: If file exceeds max_size
        TypeError: If filepath is not a Path or string-like object
        FileNotFoundError: If file does not exist
        OSError: If file size cannot be determined

    Example:
        >>> # Check file size with default 100MB limit
        >>> enforce_file_size_limit(Path("small.txt"))
        1024

        >>> # Check with custom limit
        >>> enforce_file_size_limit(Path("large.dat"), max_size=1024)
        FileSizeError: File too large: large.dat is 10.00MB, exceeds maximum of 0.00MB
    """
    # Type validation
    if not isinstance(filepath, (str, Path)):
        raise TypeError(f"Filepath must be a string or Path object, got {type(filepath)}")

    # Convert to Path object
    filepath = Path(filepath)

    # Validate max_size parameter
    if not isinstance(max_size, int) or max_size <= 0:
        raise ValueError(f"max_size must be a positive integer, got {max_size}")

    # Check if file exists
    if not filepath.exists():
        raise FileNotFoundError(f"File does not exist: {filepath}")

    # Check if it's a regular file
    if not filepath.is_file():
        raise FileSizeError(f"Path is not a regular file: {filepath}")

    # Get file size
    try:
        file_size = os.path.getsize(filepath)
    except OSError as e:
        raise OSError(f"Failed to get file size for {filepath}: {e}") from e

    # Enforce size limit
    if file_size > max_size:
        # Format sizes in human-readable form
        size_mb = file_size / (1024 * 1024)
        max_mb = max_size / (1024 * 1024)
        raise FileSizeError(
            f"File too large: {filepath} is {size_mb:.2f}MB, "
            f"exceeds maximum of {max_mb:.2f}MB"
        )

    return file_size


def validate_file_for_analysis(
    filepath: Path,
    allowed_base: Optional[Path] = None,
    max_size: int = 100 * 1024 * 1024,
) -> tuple[Path, int]:
    """
    Comprehensive validation for file analysis operations.

    Combines path security and file size validation in a single call.
    This is a convenience function that applies all security checks.

    Args:
        filepath: Path to file to validate
        allowed_base: Optional base directory to restrict to
        max_size: Maximum allowed file size in bytes (default: 100MB)

    Returns:
        Tuple of (validated_path, file_size)

    Raises:
        PathSecurityError: If path validation fails
        FileSizeError: If file size validation fails
        FileNotFoundError: If file does not exist
        TypeError: If arguments have wrong types

    Example:
        >>> # Validate file for analysis with all checks
        >>> validated_path, size = validate_file_for_analysis(
        ...     Path("source.py"),
        ...     allowed_base=Path("/project"),
        ...     max_size=50 * 1024 * 1024  # 50MB
        ... )
        >>> print(f"Validated: {validated_path}, Size: {size} bytes")
    """
    # Validate path security first
    validated_path = validate_path_security(filepath, allowed_base)

    # Then check file size
    file_size = enforce_file_size_limit(validated_path, max_size)

    return validated_path, file_size
