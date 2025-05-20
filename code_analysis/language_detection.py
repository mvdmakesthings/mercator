"""
Language detection module for Mercator code analysis toolkit.

This module provides functionality to detect programming languages from file extensions
and manage mappings between file extensions and language identifiers.
"""
import os
from typing import Dict, List, Set

# Mapping of file extensions to language identifiers
EXTENSION_TO_LANGUAGE: Dict[str, str] = {
    # Python
    ".py": "python",
    # JavaScript
    ".js": "javascript",
    ".jsx": "javascript",
    # TypeScript
    ".ts": "typescript",
    ".tsx": "typescript",
    # C#
    ".cs": "csharp",
    # Ruby
    ".rb": "ruby",
}

# Set of all supported file extensions for glob patterns
SUPPORTED_EXTENSIONS: Set[str] = set(EXTENSION_TO_LANGUAGE.keys())

# Mapping of languages to their file extensions
LANGUAGE_TO_EXTENSIONS: Dict[str, List[str]] = {}
for ext, lang in EXTENSION_TO_LANGUAGE.items():
    if lang not in LANGUAGE_TO_EXTENSIONS:
        LANGUAGE_TO_EXTENSIONS[lang] = []
    LANGUAGE_TO_EXTENSIONS[lang].append(ext)


def detect_language(filepath: str) -> str:
    """
    Detect the programming language based on file extension.

    Args:
        filepath: Path to the file to detect language for

    Returns:
        String identifier for the detected language, or "unknown" if not recognized
    """
    file_ext = os.path.splitext(filepath)[1].lower()  # Renamed ext to file_ext
    return EXTENSION_TO_LANGUAGE.get(file_ext, "unknown")


def get_supported_extensions() -> Set[str]:
    """
    Get the set of all supported file extensions.

    Returns:
        Set of supported file extensions including the dot (e.g., ".py")
    """
    return SUPPORTED_EXTENSIONS


def get_extensions_for_language(language: str) -> List[str]:
    """
    Get all file extensions associated with a specific language.

    Args:
        language: Language identifier (e.g., "python")

    Returns:
        List of file extensions for the language, or empty list if not found
    """
    return LANGUAGE_TO_EXTENSIONS.get(language, [])


def get_glob_patterns() -> List[str]:
    """
    Get glob patterns for all supported file extensions.

    Returns:
        List of glob patterns (e.g., "**/*.py", "**/*.js")
    """
    return [f"**/*{ext}" for ext in SUPPORTED_EXTENSIONS]


def get_glob_patterns_for_language(language: str) -> List[str]:
    """
    Get glob patterns for a specific language.

    Args:
        language: Language identifier (e.g., "python")

    Returns:
        List of glob patterns for the language, or empty list if not found
    """
    extensions = get_extensions_for_language(language)
    return [f"**/*{ext}" for ext in extensions]


def register_language_extension(extension: str, language: str) -> None:
    """
    Register a new file extension for a language.

    Args:
        extension: File extension including the dot (e.g., ".tsx")
        language: Language identifier (e.g., "typescript")
    """
    # pylint: disable=global-statement, global-variable-not-assigned
    global EXTENSION_TO_LANGUAGE, SUPPORTED_EXTENSIONS, LANGUAGE_TO_EXTENSIONS

    # Normalize extension to include dot and be lowercase
    if not extension.startswith("."):
        extension = f".{extension}"
    extension = extension.lower()

    # Update mappings
    EXTENSION_TO_LANGUAGE[extension] = language
    SUPPORTED_EXTENSIONS.add(extension)

    if language not in LANGUAGE_TO_EXTENSIONS:
        LANGUAGE_TO_EXTENSIONS[language] = []
    if extension not in LANGUAGE_TO_EXTENSIONS[language]:
        LANGUAGE_TO_EXTENSIONS[language].append(extension)
