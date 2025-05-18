"""
Coupling Between Objects (CBO) Metric
-------------------------------------
Measures the number of other classes to which a given class is coupled.

High coupling can make code harder to maintain, test, and reuse, 
as changes in one class may ripple through the system. Low coupling 
is a key goal in object-oriented design, promoting modularity and flexibility.
"""

def calculate_cbo_metrics(code: str, class_names):
    """Coupling Between Objects (CBO) metrics (Chidamber & Kemerer, 1994)."""
    import re
    class_coupling = {cls: set() for cls in class_names}
    for cls in class_names:
        class_body_pattern = re.compile(r'class\s+' + re.escape(cls) + r'[^\{]*\{([^}]*)\}', re.DOTALL)
        match = class_body_pattern.search(code)
        if match:
            body = match.group(1)
            for other in class_names:
                if other != cls and re.search(r'\b' + re.escape(other) + r'\b', body):
                    class_coupling[cls].add(other)
    cbo_counts = [len(coupled) for coupled in class_coupling.values()]
    max_cbo = max(cbo_counts) if cbo_counts else 0
    avg_cbo = sum(cbo_counts) / len(cbo_counts) if cbo_counts else 0
    return {
        "max_cbo": max_cbo,
        "avg_cbo": round(avg_cbo, 2)
    }
