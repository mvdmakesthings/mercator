"""
Method Length Metrics
--------------------
Measures the number of lines in each method, reporting max, min, and average method length.

Long methods are harder to understand, test, and maintain. Shorter, focused methods are a
hallmark of clean, maintainable code. This metric helps engineers identify candidates for
refactoring and improve code readability.
"""
import re


def calculate_method_length_metrics(code: str, class_names):
    """
    Calculates method length (in lines) for each method in the given code and class names.
    Returns max, min, and average method length, and per-class breakdown.
    """
    method_lengths = {}
    all_lengths = []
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
            length = len([line for line in mbody.splitlines() if line.strip()])
            method_lengths.setdefault(cls, []).append(length)
            all_lengths.append(length)
    max_length = max(all_lengths) if all_lengths else 0
    min_length = min(all_lengths) if all_lengths else 0
    avg_length = sum(all_lengths) / len(all_lengths) if all_lengths else 0
    return {
        "max_method_length": max_length,
        "min_method_length": min_length,
        "avg_method_length": round(avg_length, 2),
        "method_length_per_class": {
            cls: sum(lengths) for cls, lengths in method_lengths.items()
        },
    }
