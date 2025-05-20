"""
Lack of Cohesion in Methods (LCOM) Metric
----------------------------------------
Measures how related the methods in a class are to each other, based on shared field usage.

High LCOM values indicate low cohesion, meaning methods are largely independent
and the class may be doing too many unrelated things. Low cohesion can make code
harder to maintain and understand. This metric helps engineers identify classes
that may benefit from splitting or refactoring.
"""

import re


def calculate_lcom_metrics(code: str, class_names):
    """Lack of Cohesion in Methods (LCOM) metrics (Chidamber & Kemerer, 1994)."""

    lcom_values = []
    for cls in class_names:
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([^}]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        body = match.group(1)
        fields = set(
            re.findall(
                r"(?:int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*;", body
            )
        )
        method_pattern = re.compile(
            r"(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{([^}]*)\}",
            re.DOTALL,
        )
        methods = method_pattern.findall(body)
        method_fields = []
        for _, mbody in methods:
            used = set()
            for field in fields:
                if re.search(r"\b" + re.escape(field) + r"\b", mbody):
                    used.add(field)
            method_fields.append(used)
        n = len(method_fields)
        if n <= 1:
            lcom = 0
        else:
            ndisjoint = 0
            nintersect = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if method_fields[i].isdisjoint(method_fields[j]):
                        ndisjoint += 1
                    else:
                        nintersect += 1
            lcom = max(0, ndisjoint - nintersect)
        lcom_values.append(lcom)
    return {
        "max_lcom": max(lcom_values) if lcom_values else 0,
        "avg_lcom": round(sum(lcom_values) / len(lcom_values), 2) if lcom_values else 0,
    }
