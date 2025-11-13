"""
A simple calculator module for testing.
"""


class Calculator:
    """Basic calculator with arithmetic operations."""

    def __init__(self):
        """Initialize the calculator."""
        self.memory = 0

    def add(self, a: float, b: float) -> float:
        """Add two numbers."""
        return a + b

    def subtract(self, a: float, b: float) -> float:
        """Subtract b from a."""
        return a - b

    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers."""
        return a * b

    def divide(self, a: float, b: float) -> float:
        """Divide a by b."""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    def store(self, value: float):
        """Store a value in memory."""
        self.memory = value

    def recall(self) -> float:
        """Recall the stored value."""
        return self.memory


def calculate_average(numbers: list[float]) -> float:
    """Calculate the average of a list of numbers."""
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)
