"""
Tests for the language_detection module.
"""

import os
import pytest
from code_analysis.language_detection import (
    detect_language, 
    get_supported_extensions,
    get_extensions_for_language,
    get_glob_patterns,
    get_glob_patterns_for_language,
    register_language_extension,
    EXTENSION_TO_LANGUAGE
)

def test_detect_language():
    """Test language detection from file extensions."""
    # Test known file extensions
    assert detect_language("/path/to/file.py") == "python"
    assert detect_language("/path/to/file.js") == "javascript"
    assert detect_language("/path/to/file.jsx") == "javascript"
    assert detect_language("/path/to/file.ts") == "typescript"
    assert detect_language("/path/to/file.tsx") == "typescript"
    assert detect_language("/path/to/file.cs") == "csharp"
    assert detect_language("/path/to/file.rb") == "ruby"
    
    # Test unknown extension
    assert detect_language("/path/to/file.unknown") == "unknown"
    
    # Test case insensitivity
    assert detect_language("/path/to/file.PY") == "python"
    assert detect_language("/path/to/file.CS") == "csharp"

def test_get_supported_extensions():
    """Test retrieving supported extensions."""
    extensions = get_supported_extensions()
    assert isinstance(extensions, set)
    assert ".py" in extensions
    assert ".js" in extensions
    assert ".jsx" in extensions
    assert ".ts" in extensions
    assert ".tsx" in extensions
    assert ".cs" in extensions
    assert ".rb" in extensions

def test_get_extensions_for_language():
    """Test retrieving extensions for a specific language."""
    # Python should have only .py
    python_exts = get_extensions_for_language("python")
    assert isinstance(python_exts, list)
    assert ".py" in python_exts
    assert len(python_exts) == 1
    
    # JavaScript should have .js and .jsx
    js_exts = get_extensions_for_language("javascript")
    assert ".js" in js_exts
    assert ".jsx" in js_exts
    assert len(js_exts) == 2
    
    # Unknown language should return empty list
    unknown_exts = get_extensions_for_language("unknown_language")
    assert isinstance(unknown_exts, list)
    assert len(unknown_exts) == 0

def test_get_glob_patterns():
    """Test retrieving glob patterns for all supported languages."""
    patterns = get_glob_patterns()
    assert isinstance(patterns, list)
    assert "**/*.py" in patterns
    assert "**/*.js" in patterns
    assert "**/*.jsx" in patterns
    assert "**/*.ts" in patterns
    assert "**/*.tsx" in patterns
    assert "**/*.cs" in patterns
    assert "**/*.rb" in patterns

def test_get_glob_patterns_for_language():
    """Test retrieving glob patterns for a specific language."""
    # Python should have only "**/*.py"
    python_patterns = get_glob_patterns_for_language("python")
    assert isinstance(python_patterns, list)
    assert "**/*.py" in python_patterns
    assert len(python_patterns) == 1
    
    # JavaScript should have "**/*.js" and "**/*.jsx"
    js_patterns = get_glob_patterns_for_language("javascript")
    assert "**/*.js" in js_patterns
    assert "**/*.jsx" in js_patterns
    assert len(js_patterns) == 2
    
    # Unknown language should return empty list
    unknown_patterns = get_glob_patterns_for_language("unknown_language")
    assert isinstance(unknown_patterns, list)
    assert len(unknown_patterns) == 0

def test_register_language_extension():
    """Test registering a new language extension."""
    # Register a new extension
    register_language_extension(".swift", "swift")
    
    # Verify it was added to the mappings
    assert detect_language("/path/to/file.swift") == "swift"
    assert ".swift" in get_supported_extensions()
    assert ".swift" in get_extensions_for_language("swift")
    assert "**/*.swift" in get_glob_patterns_for_language("swift")
    
    # Test registering an extension without a dot
    register_language_extension("dart", "dart")
    assert detect_language("/path/to/file.dart") == "dart"
    
    # Test registering an extension with uppercase
    register_language_extension(".JAVA", "java")
    assert detect_language("/path/to/file.java") == "java"
    assert detect_language("/path/to/file.JAVA") == "java"
    
    # Clean up the global state for other tests
    # Note: In a real test environment, you might use setup/teardown or fixtures
    # to handle this more elegantly
    for ext in [".swift", ".dart", ".java"]:
        if ext in EXTENSION_TO_LANGUAGE:
            del EXTENSION_TO_LANGUAGE[ext]
