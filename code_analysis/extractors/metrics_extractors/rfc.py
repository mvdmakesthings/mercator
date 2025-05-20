"""
Response For a Class (RFC) Metric
---------------------------------
Measures the number of methods that can be executed in response to a message received by an object.

A high RFC value indicates a class with many responsibilities or interactions,
which can increase complexity and reduce maintainability. This metric helps engineers
identify classes that may benefit from refactoring or decomposition.
"""
import re


def calculate_rfc_metrics(code: str, class_names):
    """Response For a Class (RFC) metrics (Chidamber & Kemerer, 1994)."""
    rfc_values = []
    for cls in class_names:
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([^}]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        body = match.group(1)
        # Count all method definitions
        method_pattern = re.compile(
            r"(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{"
        )
        methods = set(method_pattern.findall(body))
        # Count all method calls in the class
        call_pattern = re.compile(r"(\w+)\s*\(")
        calls = set(call_pattern.findall(body))
        # RFC = number of methods + number of unique method calls
        rfc = len(methods.union(calls))
        rfc_values.append(rfc)
    return {
        "max_rfc": max(rfc_values) if rfc_values else 0,
        "avg_rfc": round(sum(rfc_values) / len(rfc_values), 2) if rfc_values else 0,
    }
