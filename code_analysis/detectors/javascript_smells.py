"""
JavaScript/TypeScript specific code smell detector using AST-based analysis.
"""

from __future__ import annotations

import re
from typing import List, Optional

from .base import CodeSmell, CodeSmellDetector


class JavaScriptTypeScriptSmellDetector(CodeSmellDetector):
    """JavaScript/TypeScript specific code smell detector using AST-based analysis."""

    def detect_language_specific_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        smells = []

        # Function count checks (regular + arrow functions)
        top_level_funcs = len(re.findall(r"^function ", code, re.MULTILINE))
        top_level_arrow = len(
            re.findall(r"^const [a-zA-Z0-9_]+\s*=\s*\([^)]*\)\s*=>", code, re.MULTILINE)
        )
        if top_level_funcs + top_level_arrow > 20:
            smells.append(CodeSmell("Too many functions in one file"))

        # Entity counting using shared helper
        smells.extend(self._count_entities(code, r"^class ", 10, "classes"))

        # Entry point check (only for scripts, not library modules)
        if self._should_check_entry_point(file_path):
            if not any(entry in code for entry in ["module.exports", "export default", "export function", "exports."]):
                smells.append(CodeSmell("No module export or entry point found"))

        # AST-based detection for security issues
        smells.extend(self._detect_dangerous_calls(
            code=code,
            language="javascript",
            call_node_types={"call_expression"},
            dangerous_names={"eval"},
            message_template="Use of {name}() (security risk)"
        ))

        ast_root = self._get_ast(code, "javascript")
        if ast_root:
            # Detect 'with' statements
            with_nodes = self._find_nodes_by_type(ast_root, {"with_statement"})
            for with_node in with_nodes:
                line_num = with_node.start_point[0] + 1
                smells.append(CodeSmell("Use of 'with' statement (discouraged in JS)", line_num))

        # Line-specific checks using shared pattern checking
        js_patterns = [
            (r'\bvar\s+\w+', "Use of 'var' (prefer let/const)", True, False),
            (r'[^=!]==[^=]', "Use of '==' (can cause bugs)", True, False),
        ]
        smells.extend(self._check_line_patterns(js_patterns))

        return smells
