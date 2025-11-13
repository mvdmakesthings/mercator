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
        total = len(lines)
        blank = 0
        comment = 0
        sloc = 0
        in_block_comment = False
        docstring_quote_style = None  # Track which quote style opened the docstring

        for line in lines:
            stripped = line.strip()

            # Handle block comments (C-style /* */)
            if in_block_comment and docstring_quote_style is None:
                comment += 1
                if "*/" in stripped or '"""' in stripped or "'''" in stripped:
                    in_block_comment = False
                continue

            # Handle Python docstrings (track quote style)
            if in_block_comment and docstring_quote_style is not None:
                comment += 1
                # Check if this line closes the docstring with matching quotes
                if docstring_quote_style in stripped:
                    in_block_comment = False
                    docstring_quote_style = None
                continue

            # Blank line
            if not stripped:
                blank += 1
                continue

            # Single-line comment
            if stripped.startswith("//") or stripped.startswith("#"):
                comment += 1
                continue

            # Block comment start (C-style /* */)
            if "/*" in stripped:
                comment += 1
                if "*/" not in stripped:
                    in_block_comment = True
                continue

            # Python docstrings (triple quotes)
            if stripped.startswith('"""') or stripped.startswith("'''"):
                comment += 1
                # Determine quote style
                if stripped.startswith('"""'):
                    quote_style = '"""'
                else:
                    quote_style = "'''"
                
                # Check if it's a single-line docstring (opens and closes on same line)
                if stripped.count(quote_style) >= 2:
                    # Single-line docstring, already counted as comment
                    pass
                else:
                    # Multi-line docstring, track the quote style
                    in_block_comment = True
                    docstring_quote_style = quote_style
                continue

            # Source line
            sloc += 1

        return {
            "loc": total,
            "sloc": sloc,
            "comment_lines": comment,
            "blank_lines": blank,
            "total_lines": total,  # Backward compatibility
        }
