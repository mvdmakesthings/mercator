"""
Cyclomatic Complexity Metric
---------------------------
Measures the number of linearly independent paths through a program's source code (decision points).

Higher cyclomatic complexity means more possible execution paths,
which increases testing effort and the risk of bugs. This metric helps
engineers identify complex methods that may need refactoring for simplicity and maintainability.
"""

import re


def calculate_cyclomatic_complexity_metrics(code: str, class_names):
    """
    Calculates cyclomatic complexity for each method in the given code and class names.
    Returns max, average, and per-class complexity.
    """
    complexity_per_class = {}
    total_complexity = 0
    total_methods = 0
    for cls in class_names:
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([\s\S]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        body = match.group(1)
        # Find all method starts
        method_header_pattern = re.compile(
            r"(?:public|private|protected)?\s*(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{",
            re.DOTALL,
        )
        for m in method_header_pattern.finditer(body):
            method_start = m.end()
            open_braces = 1
            i = method_start
            while open_braces > 0 and i < len(body):
                if body[i] == "{":
                    open_braces += 1
                elif body[i] == "}":
                    open_braces -= 1
                i += 1
            mbody = body[method_start : i - 1]
            # Cyclomatic complexity: 1 + number of decision points
            # Decision points: if, for, while, case, catch, &&, ||, ?:, etc.
            decisions = len(
                re.findall(
                    r"\bif\b|\bfor\b|\bwhile\b|\bcase\b|\bcatch\b|&&|\|\||\?", mbody
                )
            )
            complexity = 1 + decisions
            complexity_per_class.setdefault(cls, []).append(complexity)
            total_complexity += complexity
            total_methods += 1
    max_complexity = max(
        (max(lst) for lst in complexity_per_class.values() if lst), default=0
    )
    avg_complexity = (total_complexity / total_methods) if total_methods else 0
    return {
        "max_cyclomatic_complexity": max_complexity,
        "avg_cyclomatic_complexity": round(avg_complexity, 2),
        "cyclomatic_complexity_per_class": {
            cls: sum(lst) for cls, lst in complexity_per_class.items()
        },
    }
