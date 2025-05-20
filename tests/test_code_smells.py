"""
Unit tests for code smell detection across supported languages.
"""

import os

import pytest

from code_analysis.detectors.code_smells import detect_code_smells

SAMPLES = {
    "csharp": "sample.cs",
    "python": "sample.py",
    "javascript": "sample.js",
    "typescript": "sample.ts",
    "ruby": "sample.rb",
}

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "code_samples")


def load_sample(language):
    filename = SAMPLES[language]
    with open(os.path.join(SAMPLES_DIR, filename), encoding="utf-8") as f:
        return f.read()


@pytest.mark.parametrize("language", list(SAMPLES.keys()))
def test_detect_code_smells_runs(language):
    """Test that detect_code_smells runs without error for all languages."""
    code = load_sample(language)
    smells = detect_code_smells(code, language)
    assert isinstance(smells, list)


def test_detect_code_smells_no_language():
    """Test that detect_code_smells raises ValueError when no language is provided"""
    with pytest.raises(ValueError):
        detect_code_smells("some code", "")


def test_detect_code_smells_empty_code():
    """Test that detect_code_smells handles empty code"""
    smells = detect_code_smells("", "python")
    assert isinstance(smells, list)
    # The implementation detects "No script entry point found" for empty code
    assert len(smells) == 1
    assert "No script entry point found" in smells[0]


def test_detect_code_smells_invalid_language():
    """Test that detect_code_smells handles unsupported languages gracefully"""
    # Implementation accepts unknown languages but returns empty list
    smells = detect_code_smells("some code", "unsupported_language")
    assert isinstance(smells, list)
    assert "unknown language" in str(smells).lower() or len(smells) == 0


# --- C# ---
def test_csharp_smells():
    """Test C# code smell detection."""
    code = load_sample("csharp")
    smells = detect_code_smells(code, "csharp")
    # Should not have >10 classes
    assert not any("Too many classes" in s for s in smells)
    # Should not have 'goto', but let's add one and check
    code_with_goto = code + "\ngoto label;\nlabel:;"
    smells2 = detect_code_smells(code_with_goto, "csharp")
    assert any("goto" in s for s in smells2)
    # Should not have #region, but let's add one
    code_with_region = code + "\n#region Extra\n#endif"
    smells3 = detect_code_smells(code_with_region, "csharp")
    assert any("#region" in s for s in smells3)
    # Should not have TODO
    assert not any("TODO" in s for s in smells)
    code_with_todo = code + "\n// TODO: refactor"
    smells4 = detect_code_smells(code_with_todo, "csharp")
    assert any("TODO" in s for s in smells4)


# --- Python ---
def test_python_smells():
    """Test Python code smell detection."""
    code = load_sample("python")
    smells = detect_code_smells(code, "python")
    # Should not have >20 functions
    assert not any("Too many functions" in s for s in smells)
    # Should not have 'eval', but let's add one
    code_with_eval = code + "\neval('2+2')"
    smells2 = detect_code_smells(code_with_eval, "python")
    assert any("eval" in s for s in smells2)
    # Should not have 'global', but let's add one
    code_with_global = code + "\nglobal x"
    smells3 = detect_code_smells(code_with_global, "python")
    assert any("global" in s for s in smells3)
    # Should not have TODO
    assert not any("TODO" in s for s in smells)
    code_with_todo = code + "\n# TODO: refactor"
    smells4 = detect_code_smells(code_with_todo, "python")
    assert any("TODO" in s for s in smells4)


# --- JavaScript ---
def test_javascript_smells():
    """Test JavaScript code smell detection."""
    code = load_sample("javascript")
    smells = detect_code_smells(code, "javascript")
    # Should not have >20 functions
    assert not any("Too many functions" in s for s in smells)
    # Should not have 'var', but let's add one
    code_with_var = code + "\nvar x = 1;"
    smells2 = detect_code_smells(code_with_var, "javascript")
    assert any("var" in s for s in smells2)
    # Should not have '==', but let's add one
    code_with_eq = code + "\nif (a == b) {}"
    smells3 = detect_code_smells(code_with_eq, "javascript")
    assert any("==" in s and "===" not in s for s in smells3)
    # Should not have TODO
    assert not any("TODO" in s for s in smells)
    code_with_todo = code + "\n// TODO: refactor"
    smells4 = detect_code_smells(code_with_todo, "javascript")
    assert any("TODO" in s for s in smells4)


# --- TypeScript ---
def test_typescript_smells():
    """Test TypeScript code smell detection."""
    code = load_sample("typescript")
    smells = detect_code_smells(code, "typescript")
    # Should not have >20 functions
    assert not any("Too many functions" in s for s in smells)
    # Should not have 'var', but let's add one
    code_with_var = code + "\nvar x = 1;"
    smells2 = detect_code_smells(code_with_var, "typescript")
    assert any("var" in s for s in smells2)
    # Should not have TODO
    assert not any("TODO" in s for s in smells)
    code_with_todo = code + "\n// TODO: refactor"
    smells3 = detect_code_smells(code_with_todo, "typescript")
    assert any("TODO" in s for s in smells3)


# --- Ruby ---
def test_ruby_smells():
    """Test Ruby code smell detection."""
    code = load_sample("ruby")
    smells = detect_code_smells(code, "ruby")
    # Should not have >20 methods
    assert not any("Too many methods" in s for s in smells)
    # Should not have 'alias', but let's add one
    code_with_alias = code + "\nalias foo bar"
    smells2 = detect_code_smells(code_with_alias, "ruby")
    assert any("alias" in s for s in smells2)
    # Should not have TODO
    assert not any("TODO" in s for s in smells)
    code_with_todo = code + "\n# TODO: refactor"
    smells3 = detect_code_smells(code_with_todo, "ruby")
    assert any("TODO" in s for s in smells3)


def test_combined_smells():
    """Test that detect_code_smells identifies multiple smells in the same code"""
    code = """
    public class BadCode {
        void Method() {
            // TODO: Fix this
            goto label;
            #region Bad Practice
            var x = 5;
            #endregion
            label:;
        }
    }
    """
    smells = detect_code_smells(code, "csharp")
    assert len(smells) >= 3  # Should detect TODO, goto, and #region
    assert any("TODO" in s for s in smells)
    assert any("goto" in s for s in smells)
    assert any("#region" in s for s in smells)
