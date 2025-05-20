"""
Dead Code Metric
----------------
Detects methods that are never called (dead code) in the codebase.

Dead code increases maintenance burden, can hide bugs,
and makes the codebase harder to understand. Identifying and
removing dead code helps keep the codebase clean, efficient, and
easier to maintain.
"""
import re


def calculate_dead_code_metrics(code: str, class_names):
    """
    Detects dead (unused) methods in the given code for the provided class names.
    Returns the number and percentage of dead methods per class and overall,
    and a detailed list of dead methods with class and method names.
    """
    # Find all methods in all classes
    method_defs = {}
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
        for mname, mbody in method_pattern.findall(body):
            method_defs[f"{cls}.{mname}"] = mbody

    # Build call graph (reuse logic from fan.py)
    call_graph = {m: set() for m in method_defs}
    for m, mbody in method_defs.items():
        call_pattern = re.compile(r"(\w+)\s*\(")
        for call in call_pattern.findall(mbody):
            for target in method_defs:
                if target.endswith(f".{call}"):
                    call_graph[m].add(target)

    # Find all methods that are called by any other method
    called_methods = set()
    for callees in call_graph.values():
        called_methods.update(callees)

    # Dead methods: those that are never called by any other method
    dead_methods = [m for m in method_defs if m not in called_methods]

    # Exclude main/entry points (e.g., Main, constructors)
    dead_methods = [
        m
        for m in dead_methods
        if not (
            m.endswith(".Main") or any(m.endswith(f".{cls}") for cls in class_names)
        )
    ]

    percent_dead = (len(dead_methods) / len(method_defs)) * 100 if method_defs else 0

    # Prepare detailed dead methods list with class and method names
    dead_methods_details = []
    for dm in dead_methods:
        cls, method = dm.rsplit('.', 1)
        dead_methods_details.append({'class': cls, 'method': method})

    return {
        "dead_methods": len(dead_methods),
        "percent_dead_methods": round(percent_dead, 2),
        "dead_methods_details": dead_methods_details,
    }
