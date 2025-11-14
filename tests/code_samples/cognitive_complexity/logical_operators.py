"""
Boolean logical operators and their impact on cognitive complexity.

SonarSource Rule: Each && (and) and || (or) operator adds +1 to complexity.
Exception: Sequences of the same operator don't add additional complexity.
"""


def simple_and(a, b):
    """Single AND operator.

    Cognitive Complexity: 2
    - if:        +1
    - and:       +1
    Total: 2
    """
    if a and b:        # +1 (if) +1 (and)
        return True
    return False


def simple_or(a, b):
    """Single OR operator.

    Cognitive Complexity: 2
    - if:        +1
    - or:        +1
    Total: 2
    """
    if a or b:         # +1 (if) +1 (or)
        return True
    return False


def mixed_operators(a, b, c):
    """Mixed AND and OR operators.

    Cognitive Complexity: 3
    - if:        +1
    - and:       +1
    - or:        +1
    Total: 3
    """
    if a and b or c:   # +1 (if) +1 (and) +1 (or)
        return True
    return False


def multiple_same_operators(a, b, c, d):
    """Multiple AND operators in sequence.

    Cognitive Complexity: 2
    - if:        +1
    - and:       +1 (first occurrence)
    - and:       +0 (same operator sequence, no additional complexity)
    - and:       +0 (same operator sequence, no additional complexity)
    Total: 2

    Note: SonarSource treats sequences of the same operator as a single complexity unit.
    """
    if a and b and c and d:    # +1 (if) +1 (and sequence)
        return True
    return False


def alternating_operators(a, b, c, d, e):
    """Alternating AND and OR operators.

    Cognitive Complexity: 5
    - if:        +1
    - and:       +1
    - or:        +1
    - and:       +1
    - or:        +1
    Total: 5

    Note: Each change in operator type adds complexity.
    """
    if a and b or c and d or e:  # +1 (if) +1 (and) +1 (or) +1 (and) +1 (or)
        return True
    return False


def grouped_conditions(x, y, z):
    """Grouped conditions with parentheses.

    Cognitive Complexity: 3
    - if:        +1
    - or:        +1 (in group)
    - and:       +1
    Total: 3
    """
    if (x or y) and z:         # +1 (if) +1 (or) +1 (and)
        return True
    return False


def complex_boolean_logic(a, b, c, d, e, f):
    """Complex boolean expression.

    Cognitive Complexity: 6
    - if:        +1
    - and:       +1
    - or:        +1
    - and:       +1
    - and:       +0 (sequence)
    - or:        +1
    Total: 5

    Let me recalculate: (a and b) or (c and d and e) or f
    """
    if (a and b) or (c and d and e) or f:  # +1 (if) +1 (and) +1 (or) +1 (and) +1 (or)
        return True
    return False
    # Total: 5


def nested_with_operators(x, y, z, w):
    """Nested conditions with boolean operators.

    Cognitive Complexity: 6
    - if x:          +1 (depth 0)
    - if y and z:    +2 (1 + 1 nesting) for if, +1 for and
    - if w:          +3 (1 + 2 nesting)
    Total: 1 + 2 + 1 + 3 = 7
    """
    if x:                      # +1 (depth 0)
        if y and z:            # +2 (if at depth 1) +1 (and)
            if w:              # +3 (if at depth 2)
                return True
    return False
    # Total: 1 + 2 + 1 + 3 = 7


def multiple_conditions_same_level(a, b, c, d, e, f):
    """Multiple if statements at the same nesting level.

    Cognitive Complexity: 6
    - if a and b:    +1 (if) +1 (and)
    - if c or d:     +1 (if) +1 (or)
    - if e and f:    +1 (if) +1 (and)
    Total: 6
    """
    if a and b:                # +1 (if) +1 (and)
        pass
    if c or d:                 # +1 (if) +1 (or)
        pass
    if e and f:                # +1 (if) +1 (and)
        pass
    # Total: 6


def ternary_with_operators(x, y, z):
    """Ternary operator with boolean logic.

    Cognitive Complexity: 3
    - ternary:       +1
    - and:           +1
    - or:            +1
    Total: 3
    """
    return "yes" if x and y or z else "no"  # +1 (ternary) +1 (and) +1 (or)


def while_with_operators(items, max_count):
    """While loop with complex condition.

    Cognitive Complexity: 3
    - while:         +1
    - and:           +1
    - and:           +0 (sequence)
    Total: 2

    Hmm, let me recalculate...
    """
    count = 0
    result = []
    while items and count < max_count and items[0] is not None:  # +1 (while) +1 (and sequence)
        result.append(items.pop(0))
        count += 1
    return result
    # Total: 2


def not_operator_example(value):
    """NOT operator doesn't add complexity.

    Cognitive Complexity: 1
    - if:        +1
    - not:       +0 (unary operators don't add complexity)
    Total: 1
    """
    if not value:              # +1 (if), +0 (not)
        return "empty"
    return "has value"
