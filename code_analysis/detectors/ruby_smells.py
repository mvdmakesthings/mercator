"""
Ruby specific code smell detector using AST-based analysis.
"""

from __future__ import annotations

from typing import List, Optional

from .base import CodeSmell, CodeSmellDetector


class RubySmellDetector(CodeSmellDetector):
    """Ruby specific code smell detector using AST-based analysis."""

    def detect_language_specific_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        smells = []

        # Entity counting using shared helper
        smells.extend(self._count_entities(code, r"^def ", 20, "methods"))
        smells.extend(self._count_entities(code, r"^class ", 10, "classes"))

        # Entry point check (only for scripts, not library modules)
        if self._should_check_entry_point(file_path):
            if not any(entry in code for entry in ["if __FILE__ == $0", "module ", "def self."]):
                smells.append(CodeSmell("No script/module entry point found"))

        # AST-based detection for security issues
        smells.extend(self._detect_dangerous_calls(
            code=code,
            language="ruby",
            call_node_types={"call"},
            dangerous_names={"eval"},
            message_template="Use of {name}() (security risk)"
        ))

        # Line-specific checks using shared pattern checking
        ruby_patterns = [
            (r'\balias\s+\w+\s+\w+', "Use of 'alias' (can make code harder to follow)", True, False),
            ("BEGIN{", "Use of BEGIN/END blocks (can obscure program flow)", False, False),
            ("END{", "Use of BEGIN/END blocks (can obscure program flow)", False, False),
        ]
        smells.extend(self._check_line_patterns(ruby_patterns))

        return smells
