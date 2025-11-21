"""
Language detection module for Mercator code analysis toolkit.

This module provides functionality to detect programming languages from file extensions
and manage mappings between file extensions and language identifiers.
"""
import os
from types import MappingProxyType
from typing import FrozenSet, Mapping, Tuple

__all__ = [
    'EXTENSION_TO_LANGUAGE',
    'LANGUAGE_TO_EXTENSIONS',
    'VALID_LANGUAGES',
    'detect_language',
    'get_extensions_for_language',
    'get_glob_patterns',
    'get_glob_patterns_for_language',
    'get_supported_extensions',
    'UnsupportedLanguageError',
]

# Valid language identifiers that can be used in the system
VALID_LANGUAGES: FrozenSet[str] = frozenset({
    "python",
    "javascript",
    "typescript",
    "tsx",
    "csharp",
    "ruby",
    "rdl"
})

# Mapping of file extensions to language identifiers
EXTENSION_TO_LANGUAGE: Mapping[str, str] = MappingProxyType({
    # Python
    ".py": "python",
    # JavaScript
    ".js": "javascript",
    ".jsx": "javascript",
    # TypeScript
    ".ts": "typescript",
    # TSX (TypeScript with JSX)
    ".tsx": "tsx",
    # C#
    ".cs": "csharp",
    # Ruby
    ".rb": "ruby",
    # RDL (SQL Server Reporting Services)
    ".rdl": "rdl",
})

# Set of all supported file extensions for glob patterns
SUPPORTED_EXTENSIONS: FrozenSet[str] = frozenset(EXTENSION_TO_LANGUAGE.keys())

# Mapping of languages to their file extensions
LANGUAGE_TO_EXTENSIONS: Mapping[str, Tuple[str, ...]] = MappingProxyType({
    lang: tuple(sorted(ext for ext, l in EXTENSION_TO_LANGUAGE.items() if l == lang))
    for lang in VALID_LANGUAGES
})


class LanguageError(Exception):
    """Base exception for language-related errors."""
    pass


class UnsupportedLanguageError(LanguageError):
    """Exception raised when an unsupported language is specified."""
    pass


def detect_language(filepath: str) -> str:
    """
    Detect the programming language based on file extension.

    Args:
        filepath: Path to the file to detect language for

    Returns:
        String identifier for the detected language, or "unknown" if not recognized

    Raises:
        ValueError: If filepath is empty or None
        TypeError: If filepath is not a string
    """
    if not isinstance(filepath, str):
        raise TypeError("filepath must be a string")
    if not filepath:
        raise ValueError("filepath cannot be empty")

    file_ext = os.path.splitext(filepath)[1].lower()
    return EXTENSION_TO_LANGUAGE.get(file_ext, "unknown")


def get_supported_extensions() -> FrozenSet[str]:
    """
    Get the set of all supported file extensions.

    Returns:
        FrozenSet of supported file extensions including the dot (e.g., ".py")
    """
    return SUPPORTED_EXTENSIONS


def get_extensions_for_language(language: str) -> Tuple[str, ...]:
    """
    Get all file extensions associated with a specific language.

    Args:
        language: Language identifier (e.g., "python")

    Returns:
        Tuple of file extensions for the language

    Raises:
        UnsupportedLanguageError: If the language is not supported
        ValueError: If language is empty or None
        TypeError: If language is not a string
    """
    if not isinstance(language, str):
        raise TypeError("language must be a string")
    if not language:
        raise ValueError("language cannot be empty")
    if language not in VALID_LANGUAGES:
        valid_langs = sorted(VALID_LANGUAGES)
        raise UnsupportedLanguageError(
            f"Language '{language}' is not supported. Valid languages are: {valid_langs}"
        )

    return LANGUAGE_TO_EXTENSIONS[language]


def get_glob_patterns() -> Tuple[str, ...]:
    """
    Get glob patterns for all supported file extensions.

    Returns:
        Tuple of glob patterns (e.g., "**/*.py", "**/*.js")

    Note:
        Returns an immutable tuple - any attempt to modify it will raise an AttributeError
    """
    patterns = frozenset(f"**/*{ext}" for ext in SUPPORTED_EXTENSIONS)
    # Return an immutable tuple that will raise AttributeError on modification attempts
    return tuple(sorted(patterns))


def get_glob_patterns_for_language(language: str) -> Tuple[str, ...]:
    """
    Get glob patterns for a specific language.

    Args:
        language: Language identifier (e.g., "python")

    Returns:
        Tuple of glob patterns for the language

    Raises:
        UnsupportedLanguageError: If the language is not supported
        ValueError: If language is empty or None
        TypeError: If language is not a string
    """
    extensions = get_extensions_for_language(language)  # This will validate the language
    return tuple(f"**/*{ext}" for ext in extensions)

