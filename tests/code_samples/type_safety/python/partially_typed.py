"""Partially typed Python code with mixed coverage.

This module demonstrates inconsistent type annotations with a mix of
fully typed, partially typed, and untyped functions. This represents
a codebase in transition to type safety.

Type Safety Metrics:
- Functions with type hints: 2/3 (67%)
- Parameters with type hints: 4/6 (67%)
- Return type hints: 2/3 (67%)
- Overall coverage: ~67%
"""


def typed_func(x: int, y: str) -> bool:
    """Fully typed function with complete annotations.

    Args:
        x: An integer value
        y: A string value

    Returns:
        Always returns True in this example
    """
    return True


def partial_func(x: int, y):
    """Partially typed function with missing annotations.

    Args:
        x: An integer (typed)
        y: A sequence or string (untyped - missing type hint)

    Returns:
        Sum of x and length of y (no return type annotation)
    """
    return x + len(y)


def untyped_func(x, y):
    """Untyped function with no type annotations.

    Args:
        x: First operand (no type hint)
        y: Second operand (no type hint)

    Returns:
        Sum of x and y (no return type annotation)
    """
    return x + y


class MixedClass:
    """Class with inconsistent method typing."""

    def typed_method(self, a: int, b: int) -> int:
        """Method with complete type annotations.

        Args:
            a: First integer
            b: Second integer

        Returns:
            Sum of a and b
        """
        return a + b

    def partial_method(self, a: int, b):
        """Method with partial type annotations.

        Args:
            a: First operand (typed)
            b: Second operand (untyped)

        Returns:
            Result of operation (no return type)
        """
        return a * len(b)

    def untyped_method(self, x, y):
        """Method with no type annotations.

        Args:
            x: First argument (untyped)
            y: Second argument (untyped)

        Returns:
            Untyped result
        """
        return x - y
