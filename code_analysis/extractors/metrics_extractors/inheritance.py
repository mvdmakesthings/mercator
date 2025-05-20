"""
Inheritance Metrics (DIT, NOC)
-----------------------------
Measures the depth of inheritance tree (DIT) and number of children (NOC) for each class.

- DIT (Depth of Inheritance Tree): Indicates how deep a class is in
the inheritance hierarchy. Deep hierarchies can increase complexity
and make code harder to understand and maintain.
- NOC (Number of Children): Counts the number of immediate subclasses.
High NOC can indicate a class is heavily reused, but may also signal a
need for refactoring if it becomes a bottleneck.

These metrics help software engineers assess design complexity, understand
sclass relationships, and identify potential maintenance issues.
"""


def calculate_inheritance_metrics(code: str):
    """Inheritance metrics: DIT, NOC (Chidamber & Kemerer, 1994)."""
    import re

    class_parents = {}
    class_children = {}
    class_pattern = re.compile(r"class\s+(\w+)(\s*:\s*([\w, ]+))?")
    for match in class_pattern.finditer(code):
        cls = match.group(1)
        bases = []
        if match.group(3):
            bases = [b.strip() for b in match.group(3).split(",")]
        class_parents[cls] = bases
        for base in bases:
            class_children.setdefault(base, []).append(cls)
        class_children.setdefault(cls, [])

    def inheritance_depth(cls, seen=None):
        if seen is None:
            seen = set()
        if cls in seen or not class_parents.get(cls):
            return 0
        seen.add(cls)
        return 1 + max(
            (
                inheritance_depth(base, seen)
                for base in class_parents[cls]
                if base in class_parents
            ),
            default=0,
        )

    max_inheritance_depth = 0
    for cls in class_parents:
        max_inheritance_depth = max(max_inheritance_depth, inheritance_depth(cls))
    children_counts = [len(children) for children in class_children.values()]
    max_children = max(children_counts) if children_counts else 0
    avg_children = sum(children_counts) / len(children_counts) if children_counts else 0
    return {
        "max_inheritance_depth": max_inheritance_depth,
        "max_children": max_children,
        "avg_children": round(avg_children, 2),
    }
