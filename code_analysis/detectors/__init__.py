"""
Code smell detection module.

This module provides language-specific code smell detectors and a unified
detection API. Detectors are organized by language for better maintainability.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List, Optional

# Import base classes and data models
from .base import CodeSmell, CodeSmellDetector

# Import language-specific detectors
from .csharp_smells import CSharpSmellDetector
from .javascript_smells import JavaScriptTypeScriptSmellDetector
from .python_smells import PythonSmellDetector
from .ruby_smells import RubySmellDetector
from .typescript_smells import TypeScriptSmellDetector


# Registry of language-specific detectors
_LANGUAGE_DETECTORS = {
    "csharp": CSharpSmellDetector,
    "cs": CSharpSmellDetector,
    "python": PythonSmellDetector,
    "ruby": RubySmellDetector,
    "javascript": JavaScriptTypeScriptSmellDetector,
    "typescript": TypeScriptSmellDetector,
    "js": JavaScriptTypeScriptSmellDetector,
    "ts": TypeScriptSmellDetector,
}


@lru_cache(maxsize=1)
def _get_detector(language: str) -> Optional[CodeSmellDetector]:
    """Get a cached instance of the appropriate detector for the language."""
    detector_class = _LANGUAGE_DETECTORS.get(language.lower())
    if detector_class:
        return detector_class()  # type: ignore[abstract]
    return None


def detect_code_smells(code: str, language: str, file_path: Optional[str] = None) -> List[str]:
    """
    Detect code smells in the given code for the specified language.

    Args:
        code: The source code to analyze
        language: The programming language of the code
        file_path: Optional file path (used to determine if entry point check is needed)

    Returns:
        A list of code smell descriptions

    Raises:
        ValueError: If language is not provided

    Supported languages: csharp/cs, python, ruby, javascript/js, typescript/ts
    """
    if not language:
        raise ValueError("The 'language' parameter is required for code smell detection.")

    detector = _get_detector(language)
    if not detector:
        return [f"Unknown language: {language}"]

    # Convert CodeSmell objects to strings for backward compatibility
    return [str(smell) for smell in detector.detect_smells(code, file_path)]


# Public API
__all__ = [
    # Data models
    'CodeSmell',
    # Base class
    'CodeSmellDetector',
    # Language-specific detectors
    'CSharpSmellDetector',
    'JavaScriptTypeScriptSmellDetector',
    'PythonSmellDetector',
    'RubySmellDetector',
    'TypeScriptSmellDetector',
    # Main API function
    'detect_code_smells',
]
