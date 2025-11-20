"""
Python specific code smell detector using AST-based analysis.
"""

from __future__ import annotations

import re
from typing import List, Optional

from .base import CodeSmell, CodeSmellDetector


class PythonSmellDetector(CodeSmellDetector):
    """Python specific code smell detector using AST-based analysis."""

    def detect_language_specific_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        smells = []

        # Entity counting using shared helper
        smells.extend(self._count_entities(code, r"^def ", 20, "functions"))
        smells.extend(self._count_entities(code, r"^class ", 10, "classes"))

        # Entry point check (only for scripts, not library modules)
        if self._should_check_entry_point(file_path):
            if "if __name__ == '__main__'" not in code:
                smells.append(CodeSmell("No script entry point found"))

        # AST-based detection for security and anti-pattern issues
        smells.extend(self._detect_dangerous_calls(
            code=code,
            language="python",
            call_node_types={"call"},
            dangerous_names={"eval", "exec"},
            message_template="Use of {name}() (security risk)"
        ))

        ast_root = self._get_ast(code, "python")
        if ast_root:
            # Detect global statements
            global_nodes = self._find_nodes_by_type(ast_root, {"global_statement"})
            for global_node in global_nodes:
                line_num = global_node.start_point[0] + 1
                smells.append(CodeSmell("Use of global statement (can lead to hard-to-track state)", line_num))

        # Line-specific check for exception handling using shared pattern checking
        python_patterns = [
            (r'^except Exception', "Catching generic Exception (anti-pattern)", True, True),
        ]
        smells.extend(self._check_line_patterns(python_patterns))

        return smells
