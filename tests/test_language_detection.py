"""
Unit tests for language detection functionality.
"""
from typing import Any
import pytest

from code_analysis.language_detection import (
    EXTENSION_TO_LANGUAGE,
    LANGUAGE_TO_EXTENSIONS,
    VALID_LANGUAGES,
    detect_language,
    get_extensions_for_language,
    get_glob_patterns,
    get_glob_patterns_for_language,
    get_supported_extensions,
    UnsupportedLanguageError,
)

def test_detect_language():
    """Test language detection from file extensions."""
    # Test known file extensions
    assert detect_language("/path/to/file.py") == "python"
    assert detect_language("/path/to/file.js") == "javascript"
    assert detect_language("/path/to/file.jsx") == "javascript"
    assert detect_language("/path/to/file.ts") == "typescript"
    assert detect_language("/path/to/file.tsx") == "tsx"  # TSX is separate from TypeScript
    assert detect_language("/path/to/file.cs") == "csharp"
    assert detect_language("/path/to/file.rb") == "ruby"

    # Test unknown extension
    assert detect_language("/path/to/file.unknown") == "unknown"

    # Test case insensitivity
    assert detect_language("/path/to/file.PY") == "python"
    assert detect_language("/path/to/file.CS") == "csharp"

    # Test error cases
    with pytest.raises(TypeError, match="filepath must be a string"):
        detect_language(Any)  # type: ignore
    with pytest.raises(ValueError, match="filepath cannot be empty"):
        detect_language("")


def test_get_supported_extensions():
    """Test retrieving supported extensions."""
    extensions = get_supported_extensions()
    assert isinstance(extensions, frozenset)  # Changed from set to frozenset
    assert ".py" in extensions
    assert ".js" in extensions
    assert ".jsx" in extensions
    assert ".ts" in extensions
    assert ".tsx" in extensions
    assert ".cs" in extensions
    assert ".rb" in extensions

    # Verify immutability (frozenset is immutable by definition)
    with pytest.raises(AttributeError):
        extensions.add(".new")  # type: ignore

def test_get_extensions_for_language():
    """Test retrieving extensions for a specific language."""
    # Python should have only .py
    python_exts = get_extensions_for_language("python")
    assert isinstance(python_exts, tuple)  # Changed from list to tuple
    assert ".py" in python_exts
    assert len(python_exts) == 1

    # JavaScript should have .js and .jsx
    js_exts = get_extensions_for_language("javascript")
    assert ".js" in js_exts
    assert ".jsx" in js_exts
    assert len(js_exts) == 2

    # Test error cases
    with pytest.raises(UnsupportedLanguageError, match="Language 'unknown_language' is not supported"):
        get_extensions_for_language("unknown_language")

    with pytest.raises(TypeError, match="language must be a string"):
        get_extensions_for_language(Any)  # type: ignore

    with pytest.raises(ValueError, match="language cannot be empty"):
        get_extensions_for_language("")


def test_get_glob_patterns():
    """Test retrieving glob patterns for all supported languages."""
    patterns = get_glob_patterns()
    assert isinstance(patterns, tuple)  # Changed from list to tuple
    assert "**/*.py" in patterns
    assert "**/*.js" in patterns
    assert "**/*.jsx" in patterns
    assert "**/*.ts" in patterns
    assert "**/*.tsx" in patterns
    assert "**/*.cs" in patterns
    assert "**/*.rb" in patterns

    # Verify immutability by attempting modification
    with pytest.raises((TypeError, AttributeError)):
        patterns[0] = "**/*.new"  # This should raise an error since tuple is immutable


def test_get_glob_patterns_for_language():
    """Test retrieving glob patterns for a specific language."""
    # Python should have only "**/*.py"
    python_patterns = get_glob_patterns_for_language("python")
    assert isinstance(python_patterns, tuple)  # Changed from list to tuple
    assert "**/*.py" in python_patterns
    assert len(python_patterns) == 1

    # JavaScript should have "**/*.js" and "**/*.jsx"
    js_patterns = get_glob_patterns_for_language("javascript")
    assert "**/*.js" in js_patterns
    assert "**/*.jsx" in js_patterns
    assert len(js_patterns) == 2

    # Test error cases
    with pytest.raises(UnsupportedLanguageError, match="Language 'unknown_language' is not supported"):
        get_glob_patterns_for_language("unknown_language")

    with pytest.raises(TypeError, match="language must be a string"):
        get_glob_patterns_for_language(Any)  # type: ignore

    with pytest.raises(ValueError, match="language cannot be empty"):
        get_glob_patterns_for_language("")


def test_valid_languages():
    """Test that VALID_LANGUAGES contains expected values and is immutable."""
    assert "python" in VALID_LANGUAGES
    assert "javascript" in VALID_LANGUAGES
    assert "typescript" in VALID_LANGUAGES
    assert "tsx" in VALID_LANGUAGES  # TSX is a separate language
    assert "csharp" in VALID_LANGUAGES
    assert "ruby" in VALID_LANGUAGES

    # Verify immutability (frozenset is immutable by definition)
    with pytest.raises(AttributeError):
        VALID_LANGUAGES.add("newlang")  # type: ignore


def test_extension_mappings_immutability():
    """Test that language mappings are immutable."""
    # Test EXTENSION_TO_LANGUAGE immutability
    with pytest.raises((TypeError, AttributeError)):
        # The line below will fail because EXTENSION_TO_LANGUAGE is immutable
        EXTENSION_TO_LANGUAGE[".newext"] = "newlang"  # type: ignore

    # Test LANGUAGE_TO_EXTENSIONS immutability
    with pytest.raises((TypeError, AttributeError)):
        # The line below will fail because LANGUAGE_TO_EXTENSIONS is immutable
        LANGUAGE_TO_EXTENSIONS["python"] = (".py", ".pyw")  # type: ignore
