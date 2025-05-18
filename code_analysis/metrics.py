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

    # Advanced heuristics
    num_functions = code.count('def ') + code.count('function ') + code.count('void ') + code.count('public ') + code.count('private ') + code.count('protected ')
    num_classes = code.count('class ') + code.count('struct ') + code.count('interface ')
    avg_func_length = 0
    if num_functions > 0:
        lines = code.splitlines()
        func_lines = [i for i, line in enumerate(lines) if any(kw in line for kw in ['def ', 'function ', 'void ', 'public ', 'private ', 'protected '])]
        func_lengths = [func_lines[i+1] - func_lines[i] for i in range(len(func_lines)-1)]
        if func_lengths:
            avg_func_length = sum(func_lengths) / len(func_lengths)
        else:
            avg_func_length = len(lines) - func_lines[0] if func_lines else 0
    comment_lines = len([line for line in code.splitlines() if line.strip().startswith('//') or line.strip().startswith('#')])
    comment_ratio = comment_lines / loc if loc else 0
    return {
        "cyclomatic_complexity": complexity,
        "loc": loc,
        "maintainability_index": maintainability_index,
        "num_functions": num_functions,
        "num_classes": num_classes,
        "avg_func_length": avg_func_length,
        "comment_ratio": round(comment_ratio, 3)
    }
