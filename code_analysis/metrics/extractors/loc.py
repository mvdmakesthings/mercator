"""
Lines of Code (LOC) Metrics Extractor.

This module calculates various line count metrics including total lines,
source lines of code (SLOC), comment lines, and blank lines.

LOC metrics provide a basic measure of code size and are useful for:
- Tracking project growth over time
- Estimating development effort
- Identifying large files that may need refactoring
- Normalizing other metrics (e.g., comments per SLOC)
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo


class _LineTypeCounter:
    """
    Helper class to count different types of lines (blank, comment, source).

    Manages state machine for detecting multi-line comments and docstrings.
    """

    def __init__(self) -> None:
        """Initialize line counters and comment state."""
        self.blank = 0
        self.comment = 0
        self.sloc = 0
        self.inline_comments = 0  # Lines with end-of-line comments
        self.in_block_comment = False
        self.docstring_quote_style: Optional[str] = None

    def process_line(self, line: str) -> None:
        """
        Process a single line and update counters.

        Args:
            line: Line of source code to classify
        """
        stripped = line.strip()

        # Handle block comments (C-style /* */)
        if self._is_c_style_block_comment(stripped):
            return

        # Handle Python docstrings (triple quotes)
        if self._is_python_docstring(stripped):
            return

        # Blank line
        if not stripped:
            self.blank += 1
            return

        # Single-line comment
        if self._is_single_line_comment(stripped):
            self.comment += 1
            return

        # Block comment start (C-style /* */)
        if self._is_c_style_block_start(stripped):
            return

        # Python docstrings (triple quotes)
        if self._is_python_docstring_start(stripped):
            return

        # Source line (contains code)
        self.sloc += 1

        # Check for inline/end-of-line comments (code # comment or code // comment)
        if self._has_inline_comment(stripped):
            self.inline_comments += 1

    def _is_c_style_block_comment(self, stripped: str) -> bool:
        """
        Check if line is inside a C-style block comment.

        Args:
            stripped: Stripped line of code

        Returns:
            True if line is part of an active block comment
        """
        if self.in_block_comment and self.docstring_quote_style is None:
            self.comment += 1
            if "*/" in stripped or '"""' in stripped or "'''" in stripped:
                self.in_block_comment = False
            return True
        return False

    def _is_python_docstring(self, stripped: str) -> bool:
        """
        Check if line is inside a Python docstring.

        Args:
            stripped: Stripped line of code

        Returns:
            True if line is part of an active docstring
        """
        if self.in_block_comment and self.docstring_quote_style is not None:
            self.comment += 1
            # Check if this line closes the docstring with matching quotes
            if self.docstring_quote_style in stripped:
                self.in_block_comment = False
                self.docstring_quote_style = None
            return True
        return False

    def _is_single_line_comment(self, stripped: str) -> bool:
        """
        Check if line is a single-line comment (// or #).

        Args:
            stripped: Stripped line of code

        Returns:
            True if line starts with comment marker
        """
        return stripped.startswith("//") or stripped.startswith("#")

    def _has_inline_comment(self, stripped: str) -> bool:
        """
        Check if line has an inline/end-of-line comment.

        Detects comments that appear after code on the same line.
        Examples:
            - Python/Ruby: `code # comment`
            - C-style: `code // comment`

        Args:
            stripped: Stripped line of code

        Returns:
            True if line contains inline comment after code

        Note:
            This is a heuristic check that may have false positives with # or //
            inside strings. More sophisticated parsing would require language-
            specific AST analysis.
        """
        # Simple heuristic: look for comment markers not at the start
        # This will have false positives for # in strings, but provides
        # a reasonable estimate for inline comments
        if " #" in stripped or "\t#" in stripped:
            # Ruby/Python style inline comment
            return True
        if " //" in stripped or "\t//" in stripped:
            # C-style inline comment
            return True
        return False

    def _is_c_style_block_start(self, stripped: str) -> bool:
        """
        Check if line starts a C-style block comment (/* ... */).

        Args:
            stripped: Stripped line of code

        Returns:
            True if line begins a block comment
        """
        if "/*" in stripped:
            self.comment += 1
            if "*/" not in stripped:
                self.in_block_comment = True
            return True
        return False

    def _is_python_docstring_start(self, stripped: str) -> bool:
        """
        Check if line starts a Python docstring (''' or \"\"\").

        Args:
            stripped: Stripped line of code

        Returns:
            True if line begins a docstring
        """
        if stripped.startswith('"""') or stripped.startswith("'''"):
            self.comment += 1
            # Determine quote style
            quote_style = '"""' if stripped.startswith('"""') else "'''"

            # Check if it's a single-line docstring (opens and closes on same line)
            if stripped.count(quote_style) >= 2:
                # Single-line docstring, already counted as comment
                pass
            else:
                # Multi-line docstring, track the quote style
                self.in_block_comment = True
                self.docstring_quote_style = quote_style
            return True
        return False

    def to_dict(self, total: int) -> Dict[str, int]:
        """
        Convert counters to dictionary result.

        Args:
            total: Total number of lines in file

        Returns:
            Dictionary with line count metrics
        """
        return {
            "loc": total,
            "sloc": self.sloc,
            "comment_lines": self.comment,
            "inline_comments": self.inline_comments,
            "blank_lines": self.blank,
            "total_lines": total,  # Backward compatibility
        }


class LocExtractor:
    """
    Extracts lines of code metrics from source code.

    Calculates:
    - loc: Total lines of code (including comments and blank lines)
    - sloc: Source lines of code (excluding comments and blank lines)
    - comment_lines: Number of comment lines
    - blank_lines: Number of blank lines

    This extractor has no dependencies and serves as a foundation
    for many other metrics.
    """

    name = "loc"
    depends_on: List[str] = []

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate LOC metrics from source code.

        Args:
            code: Source code string
            classes: Extracted class information (not used for LOC)
            functions: Extracted function information (not used for LOC)
            ast_root: Optional AST root (not used for LOC)
            context: Optional context (not used for LOC)

        Returns:
            Dictionary containing:
            - loc: Total lines
            - sloc: Source lines of code
            - comment_lines: Comment lines
            - blank_lines: Blank lines
            - total_lines: Alias for loc (for backward compatibility)

        Example:
            >>> extractor = LocExtractor()
            >>> result = extractor.extract("def foo():\\n    pass\\n", [], [], None, None)
            >>> print(result['sloc'])
            2
        """
        if not code:
            return {
                "loc": 0,
                "sloc": 0,
                "comment_lines": 0,
                "blank_lines": 0,
                "total_lines": 0,
            }

        lines = code.splitlines()
        counter = _LineTypeCounter()

        for line in lines:
            counter.process_line(line)

        return counter.to_dict(total=len(lines))
