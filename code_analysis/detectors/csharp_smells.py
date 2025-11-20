"""
C# specific code smell detector.
"""

from __future__ import annotations

import re
from typing import List, Optional

from .base import CodeSmell, CodeSmellDetector


class CSharpSmellDetector(CodeSmellDetector):
    """C# specific code smell detector."""

    def detect_language_specific_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        smells = []

        # Entity counting using shared helper
        smells.extend(self._count_entities(code, r'^.*\bclass\b', 10, "classes"))

        # Entry point check (only for scripts, not library modules)
        if self._should_check_entry_point(file_path):
            if not re.search(r'(public\s+)?static\s+void\s+Main', code):
                smells.append(CodeSmell("No entry point (Main method) found"))

        # Line-specific checks using shared pattern checking
        csharp_patterns = [
            ("goto ", "Use of 'goto' statement (considered harmful)", False, False),
            ("#region", "Use of #region (may indicate large/complex code blocks)", False, False),
            ("catch (Exception", "Catching generic Exception (anti-pattern)", False, False),
        ]
        smells.extend(self._check_line_patterns(csharp_patterns))

        # Special case: public static without readonly (requires negative condition)
        for i, line in enumerate(self.lines or [], 1):
            if "public static" in line and "readonly" not in line:
                smells.append(CodeSmell("Public static fields (can lead to global state)", i))

        return smells
