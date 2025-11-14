"""
Ternary (conditional) operator examples for cognitive complexity.

SonarSource Rule: Ternary operators (? : in JS, if-else in Python) add +1 complexity.
Nested ternaries add additional complexity with nesting penalty.
"""


def simple_ternary(x):
    """Simple ternary expression.

    Cognitive Complexity: 1
    - ternary (if-else): +1
    Total: 1
    """
    return "positive" if x > 0 else "negative"  # +1


def nested_ternary(x, y):
    """Nested ternary expressions.

    Cognitive Complexity: 3
    - outer ternary:     +1 (depth 0)
    - inner ternary:     +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    return "a" if x > 0 else ("b" if y > 0 else "c")  # +1, +2 (nested)


def deeply_nested_ternary(a, b, c, d):
    """Three levels of nested ternaries.

    Cognitive Complexity: 6
    - level 1:   +1 (depth 0)
    - level 2:   +2 (1 + 1 nesting)
    - level 3:   +3 (1 + 2 nesting)
    Total: 1 + 2 + 3 = 6
    """
    return "w" if a else ("x" if b else ("y" if c else "z"))  # +1, +2, +3


def ternary_with_operators(x, y, z):
    """Ternary with boolean operators.

    Cognitive Complexity: 3
    - ternary:   +1
    - and:       +1
    - or:        +1
    Total: 3
    """
    return "yes" if x and y or z else "no"  # +1 (ternary) +1 (and) +1 (or)


def multiple_ternaries_same_level(a, b, c):
    """Multiple ternaries at the same level (no nesting).

    Cognitive Complexity: 3
    - first ternary:     +1
    - second ternary:    +1
    - third ternary:     +1
    Total: 3
    """
    x = "positive" if a > 0 else "negative"     # +1
    y = "even" if b % 2 == 0 else "odd"         # +1
    z = "large" if c > 100 else "small"         # +1
    return x, y, z


def ternary_in_function_call(values):
    """Ternary used inside function arguments.

    Cognitive Complexity: 2
    - for loop:      +1 (depth 0)
    - ternary:       +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    return [abs(x) if x < 0 else x for x in values]  # +1 (comprehension) +2 (ternary nested)


def ternary_in_nested_structure(items):
    """Ternary inside nested structure.

    Cognitive Complexity: 6
    - if items:          +1 (depth 0)
    - for item in items: +2 (1 + 1 nesting)
    - ternary:           +3 (1 + 2 nesting)
    Total: 1 + 2 + 3 = 6
    """
    if items:                                    # +1 (depth 0)
        return [
            item * 2 if item > 0 else item       # +2 (for) +3 (ternary)
            for item in items
        ]
    return []


def chained_ternaries(value):
    """Chained ternaries simulating if-elif-else.

    Cognitive Complexity: 4
    - first ternary:     +1
    - second ternary:    +2 (nested in else)
    - third ternary:     +3 (nested deeper)
    Total: 1 + 2 + 3 = 6

    Note: This is the ternary equivalent of if-elif-elif-else chain.
    """
    return (
        "very small" if value < 10 else     # +1
        "small" if value < 50 else          # +2 (nested in else)
        "medium" if value < 100 else        # +3 (nested deeper)
        "large"
    )


def ternary_assignment_in_loop(data):
    """Ternary used for conditional assignment in loop.

    Cognitive Complexity: 3
    - for item in data:  +1 (depth 0)
    - ternary:           +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    results = []
    for item in data:                            # +1 (depth 0)
        value = item.value if hasattr(item, 'value') else 0  # +2 (1 + 1 nesting)
        results.append(value)
    return results


def ternary_with_nested_condition(x, y):
    """Ternary with nested if statement.

    Cognitive Complexity: 5
    - if y > 0:          +1 (depth 0)
    - ternary:           +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    if y > 0:                                    # +1 (depth 0)
        return "positive" if x > 0 else "negative"  # +2 (1 + 1 nesting)
    return "zero"


def complex_ternary_expression(a, b, c, d):
    """Complex ternary with multiple boolean operators.

    Cognitive Complexity: 5
    - ternary:       +1
    - and:           +1
    - or:            +1
    - and:           +1
    Total: 4
    """
    return "match" if (a and b) or (c and d) else "no match"  # +1 (ternary) +1 (and) +1 (or) +1 (and)


def ternary_in_return_with_nesting(items, threshold):
    """Ternary in return statement within nested structure.

    Cognitive Complexity: 4
    - if items:              +1 (depth 0)
    - ternary (len check):   +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    if items:                                    # +1 (depth 0)
        return "many" if len(items) > threshold else "few"  # +2 (1 + 1 nesting)
    return "none"


def mixed_conditionals(x, y, z):
    """Mix of regular if statements and ternaries.

    Cognitive Complexity: 5
    - if x > 0:          +1 (depth 0)
    - ternary:           +2 (1 + 1 nesting)
    - elif y > 0:        +1 (elif at depth 0)
    Total: 1 + 2 + 1 = 4
    """
    if x > 0:                                    # +1 (depth 0)
        return "positive" if x > 10 else "small positive"  # +2 (1 + 1 nesting)
    elif y > 0:                                  # +1 (elif)
        return "y is positive"
    return "both non-positive"


def walrus_with_ternary(data):
    """Walrus operator with ternary (Python 3.8+).

    Cognitive Complexity: 2
    - if (walrus):       +1
    - ternary:           +2 (1 + 1 nesting)
    Total: 1 + 2 = 3
    """
    if (n := len(data)) > 0:                     # +1 (depth 0)
        return "even" if n % 2 == 0 else "odd"   # +2 (1 + 1 nesting)
    return "empty"


class TernaryExample:
    """Class demonstrating ternaries in methods."""

    def __init__(self, value):
        """Constructor with ternary.

        Cognitive Complexity: 1
        - ternary:   +1
        Total: 1
        """
        self.value = abs(value) if value < 0 else value  # +1

    def get_status(self):
        """Method with nested ternaries.

        Cognitive Complexity: 3
        - outer ternary:     +1
        - inner ternary:     +2 (nested)
        Total: 3
        """
        return (
            "positive" if self.value > 0 else
            ("zero" if self.value == 0 else "negative")  # +1, +2 (nested)
        )

    def process(self, items):
        """Method with ternary in loop.

        Cognitive Complexity: 3
        - for item in items: +1
        - ternary:           +2 (1 + 1 nesting)
        Total: 3
        """
        return [
            item + self.value if item > 0 else item  # +1 (for) +2 (ternary)
            for item in items
        ]
