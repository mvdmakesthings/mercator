"""
Lines of Code (LOC) Metrics
--------------------------
Measures the total lines of code, source lines (SLOC), comment lines, and blank lines in a file or module.

LOC metrics provide a basic measure of code size and are useful for tracking project growth, estimating effort, and identifying large or complex files that may need refactoring.
"""

import re

def calculate_loc_metrics(code: str):
    """
    Calculates lines of code (LOC), source lines of code (SLOC), comment lines, and blank lines.
    Returns a dictionary with these metrics.
    """
    lines = code.splitlines()
    total = len(lines)
    blank = sum(1 for line in lines if not line.strip())
    comment = 0
    sloc = 0
    in_block_comment = False
    for line in lines:
        stripped = line.strip()
        if in_block_comment:
            comment += 1
            if '*/' in stripped:
                in_block_comment = False
            continue
        if stripped.startswith('//'):
            comment += 1
        elif '/*' in stripped:
            comment += 1
            if '*/' not in stripped:
                in_block_comment = True
        elif stripped == '':
            continue
        else:
            sloc += 1
    return {
        "loc": total,
        "sloc": sloc,
        "comment_lines": comment,
        "blank_lines": blank
    }
