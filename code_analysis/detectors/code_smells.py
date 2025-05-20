"""
Detect common code smells in source code.
"""

import re

# Language-specific smell checkers


def _csharp_smells(code):
    smells = []
    if code.count("class ") > 10:
        smells.append("Too many classes in one file")
    if (
        code.count("public static void Main") == 0
        and code.count("static void Main") == 0
    ):
        smells.append("No entry point (Main method) found")
    if any("goto " in line for line in code.splitlines()):
        smells.append("Use of 'goto' statement (considered harmful)")
    if any("#region" in line for line in code.splitlines()):
        smells.append("Use of #region (may indicate large/complex code blocks)")
    if any("catch (Exception" in line for line in code.splitlines()):
        smells.append("Catching generic Exception (anti-pattern)")
    if any(
        "public static" in line and "readonly" not in line for line in code.splitlines()
    ):
        smells.append("Public static fields (can lead to global state)")
    return smells


def _python_smells(code):
    smells = []
    # Only count top-level functions (not indented)
    top_level_funcs = len(re.findall(r"^def ", code, re.MULTILINE))
    if top_level_funcs > 20:
        smells.append("Too many functions in one file")
    if "if __name__ == '__main__'" not in code:
        smells.append("No script entry point found")
    class_count = len(re.findall(r"^class ", code, re.MULTILINE))
    if class_count > 10:
        smells.append("Too many classes in one file")
    if any("eval(" in line for line in code.splitlines()):
        smells.append("Use of eval() (security risk)")
    if any("exec(" in line for line in code.splitlines()):
        smells.append("Use of exec() (security risk)")
    if any("except Exception" in line for line in code.splitlines()):
        smells.append("Catching generic Exception (anti-pattern)")
    if any("global " in line for line in code.splitlines()):
        smells.append("Use of global statement (can lead to hard-to-track state)")
    return smells


def _js_ts_smells(code):
    smells = []
    # Only count top-level functions (not indented)
    top_level_funcs = len(re.findall(r"^function ", code, re.MULTILINE))
    top_level_arrow = len(
        re.findall(r"^const [a-zA-Z0-9_]+\s*=\s*\([^)]*\)\s*=>", code, re.MULTILINE)
    )
    if top_level_funcs + top_level_arrow > 20:
        smells.append("Too many functions in one file")
    class_count = len(re.findall(r"^class ", code, re.MULTILINE))
    if class_count > 10:
        smells.append("Too many classes in one file")
    if not any(
        entry in code
        for entry in ["module.exports", "export default", "export function", "exports."]
    ):
        smells.append("No module export or entry point found")
    if any("var " in line for line in code.splitlines()):
        smells.append("Use of 'var' (prefer let/const)")
    # Use regex to match '==' not part of '==='
    if re.search(r"(^|[^=])==([^=]|$)", code):
        smells.append("Use of '==' (can cause bugs)")
    if any("eval(" in line for line in code.splitlines()):
        smells.append("Use of eval() (security risk)")
    if any("with (" in line for line in code.splitlines()):
        smells.append("Use of 'with' statement (discouraged in JS)")
    return smells


def _ruby_smells(code):
    smells = []
    # Only count top-level methods (not indented)
    top_level_methods = len(re.findall(r"^def ", code, re.MULTILINE))
    if top_level_methods > 20:
        smells.append("Too many methods in one file")
    class_count = len(re.findall(r"^class ", code, re.MULTILINE))
    if class_count > 10:
        smells.append("Too many classes in one file")
    if not any(
        entry in code for entry in ["if __FILE__ == $0", "module ", "def self."]
    ):
        smells.append("No script/module entry point found")
    if any("alias " in line for line in code.splitlines()):
        smells.append("Use of 'alias' (can make code harder to follow)")
    if any("eval(" in line for line in code.splitlines()):
        smells.append("Use of eval() (security risk)")
    if any("BEGIN{" in line or "END{" in line for line in code.splitlines()):
        smells.append("Use of BEGIN/END blocks (can obscure program flow)")
    return smells


_LANGUAGE_SMELL_CHECKERS = {
    "csharp": _csharp_smells,
    "cs": _csharp_smells,
    "python": _python_smells,
    "ruby": _ruby_smells,
    "javascript": _js_ts_smells,
    "typescript": _js_ts_smells,
    "js": _js_ts_smells,
    "ts": _js_ts_smells,
}


def detect_code_smells(code: str, language: str):
    """
    Detect code smells in the given code for the specified language.
    Returns a list of code smell descriptions.
    Supported languages: csharp, python, ruby, javascript, typescript
    Raises ValueError if language is not provided.
    """
    if not language:
        raise ValueError(
            "The 'language' parameter is required for code smell detection."
        )
    smells = []
    # Common smells for all languages
    if any(len(line) > 120 for line in code.splitlines()):
        smells.append("Long line detected (>120 chars)")
    if "TODO" in code:
        smells.append("TODO comments present")
    # Language-specific smells
    checker = _LANGUAGE_SMELL_CHECKERS.get(language.lower())
    if checker:
        smells.extend(checker(code))
    return smells
