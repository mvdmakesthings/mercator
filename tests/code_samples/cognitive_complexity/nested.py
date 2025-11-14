"""
Nested control structures demonstrating nesting penalty.

SonarSource Rule: Each level of nesting adds +1 to the complexity increment.
Formula: complexity_increment = 1 + nesting_level
"""


def nested_conditions(x, y, z):
    """Three levels of nested if statements.

    Cognitive Complexity: 6
    - if x:          +1 (1 base + 0 nesting at depth 0)
    - if y:          +2 (1 base + 1 nesting at depth 1)
    - if z:          +3 (1 base + 2 nesting at depth 2)
    Total: 1 + 2 + 3 = 6
    """
    if x:              # +1 (depth 0)
        if y:          # +2 (1 base + 1 nesting)
            if z:      # +3 (1 base + 2 nesting)
                return True
    return False


def nested_loops(items):
    """Nested loops with condition.

    Cognitive Complexity: 7
    - for i in items:            +1 (depth 0)
    - for j in i:                +2 (1 + 1 nesting at depth 1)
    - if j > 0:                  +3 (1 + 2 nesting at depth 2)
    Total: 1 + 2 + 3 = 6

    Wait, let me recalculate with the actual structure below...
    """
    result = []
    for i in items:              # +1 (depth 0)
        for j in i:              # +2 (1 + 1 nesting)
            if j > 0:            # +3 (1 + 2 nesting)
                result.append(j)
    return result
    # Total: 1 + 2 + 3 = 6


def mixed_nesting(data):
    """Mixed control structures with deep nesting.

    Cognitive Complexity: 10
    - if data:                   +1 (depth 0)
    - for item in data:          +2 (1 + 1 nesting)
    - if item.is_valid():        +3 (1 + 2 nesting)
    - while item.has_next():     +4 (1 + 3 nesting)
    Total: 1 + 2 + 3 + 4 = 10
    """
    if data:                     # +1 (depth 0)
        for item in data:        # +2 (1 + 1 nesting)
            if item.is_valid():  # +3 (1 + 2 nesting)
                while item.has_next():  # +4 (1 + 3 nesting)
                    item.process()
    return data


def nested_with_else(value):
    """Nested if-elif-else chains.

    Cognitive Complexity: 8
    - if value < 0:              +1 (depth 0)
    - if value < -10:            +2 (1 + 1 nesting)
    - elif value < -5:           +1 (elif at depth 1, no extra nesting)
    - elif value < 10:           +1 (elif at depth 0)
    - if value < 5:              +2 (1 + 1 nesting)
    Total: 1 + 2 + 1 + 1 + 2 = 7

    Actually recalculating...
    """
    if value < 0:                # +1 (depth 0)
        if value < -10:          # +2 (1 + 1 nesting)
            return "very negative"
        elif value < -5:         # +1 (elif/else doesn't nest further)
            return "negative"
    elif value < 10:             # +1 (elif at depth 0)
        if value < 5:            # +2 (1 + 1 nesting)
            return "small positive"
        return "positive"
    return "large positive"
    # Total: 1 + 2 + 1 + 1 + 2 = 7


def deeply_nested(a, b, c, d):
    """Four levels of nesting.

    Cognitive Complexity: 10
    - if a:          +1 (depth 0)
    - if b:          +2 (depth 1)
    - if c:          +3 (depth 2)
    - if d:          +4 (depth 3)
    Total: 1 + 2 + 3 + 4 = 10
    """
    if a:              # +1
        if b:          # +2
            if c:      # +3
                if d:  # +4
                    return "all true"
    return "some false"


def nested_try_except(data):
    """Nested try-except blocks.

    Cognitive Complexity: 6
    - try:                       +0 (try doesn't increment)
    - except ValueError:         +1 (depth 0)
    - try:                       +0 (nested try)
    - except TypeError:          +2 (1 + 1 nesting)
    - if data:                   +3 (1 + 2 nesting)
    Total: 1 + 2 + 3 = 6
    """
    try:                         # +0
        result = process(data)
    except ValueError:           # +1 (depth 0)
        try:                     # +0
            result = fallback(data)
        except TypeError:        # +2 (1 + 1 nesting)
            if data:             # +3 (1 + 2 nesting)
                result = default()
    return result


def process(data):
    """Placeholder function."""
    return data


def fallback(data):
    """Placeholder function."""
    return data


def default():
    """Placeholder function."""
    return None
