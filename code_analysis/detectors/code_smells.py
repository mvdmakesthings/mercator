"""
Detect common code smells in source code.

This module provides a flexible and extensible way to detect code smells in different
programming languages. It uses a plugin-based architecture where each language has its
own detector class inheriting from a base detector.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
import re
from functools import lru_cache

@dataclass
class CodeSmell:
    """Represents a detected code smell with description and optional line number."""
    description: str
    line_number: Optional[int] = None

    def __str__(self) -> str:
        if self.line_number is not None:
            return f"Line {self.line_number}: {self.description}"
        return self.description


class CodeSmellDetector(ABC):
    """Base class for language-specific code smell detectors."""

    def __init__(self):
        self._cached_lines = None
        self._cached_code = None

    @property
    def lines(self) -> Optional[List[str]]:
        """Get cached lines of code."""
        return self._cached_lines

    def _prepare_code(self, code: str) -> None:
        """Prepare and cache code for analysis."""
        if code != self._cached_code:
            self._cached_lines = code.splitlines()
            self._cached_code = code

    @abstractmethod
    def detect_language_specific_smells(self, code: str) -> List[CodeSmell]:
        """Detect language-specific code smells."""
        pass

    def detect_common_smells(self, code: str) -> List[CodeSmell]:
        """Detect smells common to all languages."""
        self._prepare_code(code)
        smells = []

        # Check line length
        for i, line in enumerate(self.lines or [], 1):
            if len(line) > 120:
                smells.append(CodeSmell("Long line detected (>120 chars)", i))

        # Check for TODOs
        for i, line in enumerate(self.lines or [], 1):
            if "TODO" in line:
                smells.append(CodeSmell("TODO comment present", i))

        return smells

    def detect_smells(self, code: str) -> List[CodeSmell]:
        """Main method to detect all code smells."""
        if not code:
            return [CodeSmell("No script entry point found")]

        self._prepare_code(code)
        smells = self.detect_common_smells(code)
        smells.extend(self.detect_language_specific_smells(code))
        return smells


class CSharpSmellDetector(CodeSmellDetector):
    """C# specific code smell detector."""

    def detect_language_specific_smells(self, code: str) -> List[CodeSmell]:
        smells = []

        # Class count check
        class_matches = re.finditer(r'^.*\bclass\b', code, re.MULTILINE)
        class_count = sum(1 for _ in class_matches)
        if class_count > 10:
            smells.append(CodeSmell("Too many classes in one file"))

        # Entry point check
        if not re.search(r'(public\s+)?static\s+void\s+Main', code):
            smells.append(CodeSmell("No entry point (Main method) found"))

        # Line-specific checks
        for i, line in enumerate(self.lines or [], 1):
            if "goto " in line:
                smells.append(CodeSmell("Use of 'goto' statement (considered harmful)", i))
            if "#region" in line:
                smells.append(CodeSmell("Use of #region (may indicate large/complex code blocks)", i))
            if "catch (Exception" in line:
                smells.append(CodeSmell("Catching generic Exception (anti-pattern)", i))
            if "public static" in line and "readonly" not in line:
                smells.append(CodeSmell("Public static fields (can lead to global state)", i))

        return smells


class PythonSmellDetector(CodeSmellDetector):
    """Python specific code smell detector."""

    def detect_language_specific_smells(self, code: str) -> List[CodeSmell]:
        smells = []

        # Function count check
        top_level_funcs = len(re.findall(r"^def ", code, re.MULTILINE))
        if top_level_funcs > 20:
            smells.append(CodeSmell("Too many functions in one file"))

        # Entry point check
        if "if __name__ == '__main__'" not in code:
            smells.append(CodeSmell("No script entry point found"))

        # Class count check
        class_count = len(re.findall(r"^class ", code, re.MULTILINE))
        if class_count > 10:
            smells.append(CodeSmell("Too many classes in one file"))

        # Line-specific checks
        for i, line in enumerate(self.lines or [], 1):
            if "eval(" in line:
                smells.append(CodeSmell("Use of eval() (security risk)", i))
            if "exec(" in line:
                smells.append(CodeSmell("Use of exec() (security risk)", i))
            if "except Exception" in line:
                smells.append(CodeSmell("Catching generic Exception (anti-pattern)", i))
            if "global " in line:
                smells.append(CodeSmell("Use of global statement (can lead to hard-to-track state)", i))

        return smells


class JavaScriptTypeScriptSmellDetector(CodeSmellDetector):
    """JavaScript/TypeScript specific code smell detector."""

    def detect_language_specific_smells(self, code: str) -> List[CodeSmell]:
        smells = []

        # Function count checks
        top_level_funcs = len(re.findall(r"^function ", code, re.MULTILINE))
        top_level_arrow = len(
            re.findall(r"^const [a-zA-Z0-9_]+\s*=\s*\([^)]*\)\s*=>", code, re.MULTILINE)
        )
        if top_level_funcs + top_level_arrow > 20:
            smells.append(CodeSmell("Too many functions in one file"))

        # Class count check
        class_count = len(re.findall(r"^class ", code, re.MULTILINE))
        if class_count > 10:
            smells.append(CodeSmell("Too many classes in one file"))

        # Entry point check
        if not any(entry in code for entry in ["module.exports", "export default", "export function", "exports."]):
            smells.append(CodeSmell("No module export or entry point found"))

        # Line-specific checks
        for i, line in enumerate(self.lines or [], 1):
            if "var " in line:
                smells.append(CodeSmell("Use of 'var' (prefer let/const)", i))
            if re.search(r"(^|[^=])==([^=]|$)", line):
                smells.append(CodeSmell("Use of '==' (can cause bugs)", i))
            if "eval(" in line:
                smells.append(CodeSmell("Use of eval() (security risk)", i))
            if "with (" in line:
                smells.append(CodeSmell("Use of 'with' statement (discouraged in JS)", i))

        return smells


class RubySmellDetector(CodeSmellDetector):
    """Ruby specific code smell detector."""

    def detect_language_specific_smells(self, code: str) -> List[CodeSmell]:
        smells = []

        # Method count check
        top_level_methods = len(re.findall(r"^def ", code, re.MULTILINE))
        if top_level_methods > 20:
            smells.append(CodeSmell("Too many methods in one file"))

        # Class count check
        class_count = len(re.findall(r"^class ", code, re.MULTILINE))
        if class_count > 10:
            smells.append(CodeSmell("Too many classes in one file"))

        # Entry point check
        if not any(entry in code for entry in ["if __FILE__ == $0", "module ", "def self."]):
            smells.append(CodeSmell("No script/module entry point found"))

        # Line-specific checks
        for i, line in enumerate(self.lines or [], 1):
            if "alias " in line:
                smells.append(CodeSmell("Use of 'alias' (can make code harder to follow)", i))
            if "eval(" in line:
                smells.append(CodeSmell("Use of eval() (security risk)", i))
            if "BEGIN{" in line or "END{" in line:
                smells.append(CodeSmell("Use of BEGIN/END blocks (can obscure program flow)", i))

        return smells


# Registry of language-specific detectors
_LANGUAGE_DETECTORS = {
    "csharp": CSharpSmellDetector,
    "cs": CSharpSmellDetector,
    "python": PythonSmellDetector,
    "ruby": RubySmellDetector,
    "javascript": JavaScriptTypeScriptSmellDetector,
    "typescript": JavaScriptTypeScriptSmellDetector,
    "js": JavaScriptTypeScriptSmellDetector,
    "ts": JavaScriptTypeScriptSmellDetector,
}


@lru_cache(maxsize=1)
def _get_detector(language: str) -> Optional[CodeSmellDetector]:
    """Get a cached instance of the appropriate detector for the language."""
    detector_class = _LANGUAGE_DETECTORS.get(language.lower())
    if detector_class:
        return detector_class()
    return None


def detect_code_smells(code: str, language: str) -> List[str]:
    """
    Detect code smells in the given code for the specified language.

    Args:
        code: The source code to analyze
        language: The programming language of the code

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
    return [str(smell) for smell in detector.detect_smells(code)]