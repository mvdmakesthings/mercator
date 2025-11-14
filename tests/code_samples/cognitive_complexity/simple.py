"""
Simple linear functions with zero cognitive complexity.

These functions demonstrate the baseline - code with no control flow structures,
no nesting, and no boolean operators has zero cognitive complexity.
"""


def simple_function():
    """A simple linear function with no control flow.

    Cognitive Complexity: 0
    - No if/else statements
    - No loops
    - No boolean operators
    - No recursion
    """
    x = 10
    y = 20
    return x + y


def simple_with_calculations():
    """Linear function with multiple calculations.

    Cognitive Complexity: 0
    - Multiple statements don't add complexity
    - Mathematical operations don't add complexity
    """
    a = 5
    b = 10
    c = a + b
    d = c * 2
    result = d / 3
    return result


def simple_with_calls():
    """Function with method calls but no control flow.

    Cognitive Complexity: 0
    - Function calls don't add complexity
    - Chained methods don't add complexity
    """
    data = "hello world"
    processed = data.strip().upper().replace(" ", "_")
    return processed


class SimpleClass:
    """Class with simple methods.

    Cognitive Complexity per method: 0
    """

    def __init__(self, value):
        """Constructor with no control flow."""
        self.value = value

    def get_value(self):
        """Simple getter."""
        return self.value

    def set_value(self, new_value):
        """Simple setter."""
        self.value = new_value

    def calculate(self):
        """Simple calculation."""
        return self.value * 2 + 10
