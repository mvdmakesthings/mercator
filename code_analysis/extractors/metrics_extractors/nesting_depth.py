"""
Nesting Depth Metrics
--------------------
Measures the maximum and average nesting depth of control
structures (if, for, while, etc.) in methods.

Deeply nested code is harder to read, understand, and maintain,
and is more prone to bugs. This metric helps engineers identify
overly complex logic and refactor for clarity and maintainability.
"""

import re


def calculate_nesting_depth(code: str, class_names):
    """
    Calculates the maximum and average nesting depth of control structures
    (if, for, while, switch, etc.) for each method in the given code.
    Returns max and average nesting depth across all methods.
    """
    control_keywords = [
        r"if",
        r"for",
        r"while",
        r"switch",
        r"catch",
        r"else if",
        r"else",
        r"try",
    ]
    # Find all methods in all classes
    method_bodies = []
    for cls in class_names:
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([\s\S]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        body = match.group(1)
        method_pattern = re.compile(
            r"(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{([\s\S]*?)\}",
            re.DOTALL,
        )
        for _, mbody in method_pattern.findall(body):
            method_bodies.append(mbody)

    def get_max_depth(code):
        # Remove strings and comments for robustness
        code = re.sub(r"//.*", "", code)
        code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
        code = re.sub(r'".*?"', "", code)
        # Tokenize by braces
        max_depth = 0
        current_depth = 0
        for line in code.splitlines():
            # Count opening/closing braces
            opens = line.count("{")
            closes = line.count("}")
            current_depth += opens
            if any(re.search(rf"\b{kw}\b", line) for kw in control_keywords):
                if current_depth > max_depth:
                    max_depth = current_depth
            current_depth -= closes
            if current_depth < 0:
                current_depth = 0
        return max_depth

    depths = [get_max_depth(mbody) for mbody in method_bodies]
    max_nesting = max(depths) if depths else 0
    avg_nesting = sum(depths) / len(depths) if depths else 0
    return {
        "max_nesting_depth": max_nesting,
        "avg_nesting_depth": round(avg_nesting, 2),
    }
