# pylint: disable=line-too-long
"""
Metrics calculation utilities for code analysis.
"""

def calculate_metrics(code: str):
    """
    Calculate code metrics such as cyclomatic complexity and maintainability index.
    Returns a dictionary of metrics.
    """
    # Simple cyclomatic complexity: count 'if', 'for', 'while', 'case', 'catch', '&&', '||', '?'
    complexity = sum(code.count(kw) for kw in ["if", "for", "while", "case", "catch", "&&", "||", "?"])
    loc = len([line for line in code.splitlines() if line.strip() and not line.strip().startswith("//")])
    maintainability_index = max(0, 100 - complexity * 2 - loc // 50)
    return {
        "cyclomatic_complexity": complexity,
        "loc": loc,
        "maintainability_index": maintainability_index
    }
