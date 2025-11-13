"""
Utility functions for the sample project.
"""
import math
from typing import Optional


def is_prime(n: int) -> bool:
    """Check if a number is prime."""
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True


def fibonacci(n: int) -> int:
    """Calculate the nth Fibonacci number."""
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    else:
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b


class StringHelper:
    """Helper class for string operations."""

    @staticmethod
    def reverse(text: str) -> str:
        """Reverse a string."""
        return text[::-1]

    @staticmethod
    def capitalize_words(text: str) -> str:
        """Capitalize the first letter of each word."""
        return ' '.join(word.capitalize() for word in text.split())

    @staticmethod
    def find_substring(text: str, pattern: str) -> Optional[int]:
        """Find the first occurrence of a pattern in text."""
        try:
            return text.index(pattern)
        except ValueError:
            return None
