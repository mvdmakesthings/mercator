"""
Comment Density Metric
---------------------
Measures the ratio of comment lines to total lines of code.

A higher comment density can indicate better code documentation,
which aids maintainability and knowledge transfer. However,
excessive or outdated comments can also be a maintenance burden.
This metric helps engineers balance code clarity and documentation quality.
"""


def calculate_comment_density_metrics(code: str):
    """
    Comment density: Ratio of comment lines to total lines of code.
    See: Fenton & Pfleeger, 1998.
    """
    lines = code.splitlines()
    total_lines = len([line for line in lines if line.strip()])
    comment_lines = len(
        [
            line
            for line in lines
            if line.strip().startswith("//") or line.strip().startswith("#")
        ]
    )
    comment_density = comment_lines / total_lines if total_lines else 0
    return {
        "comment_density": round(comment_density, 3),
        "comment_lines": comment_lines,
        "total_lines": total_lines,
    }
