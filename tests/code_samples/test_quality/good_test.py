"""
Good Test Example - Python
This file demonstrates well-written pytest tests with clear naming,
appropriate number of assertions, and good test structure.
"""

import pytest
from typing import List


class Calculator:
    """Simple calculator for testing."""

    def add(self, a: int, b: int) -> int:
        return a + b

    def divide(self, a: int, b: int) -> float:
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b


def test_calculator_add_positive_numbers():
    """Test adding two positive numbers returns correct sum."""
    calc = Calculator()
    result = calc.add(5, 3)
    assert result == 8


def test_calculator_add_negative_numbers():
    """Test adding negative numbers works correctly."""
    calc = Calculator()
    result = calc.add(-5, -3)
    assert result == -8
    assert isinstance(result, int)


def test_calculator_divide_valid_numbers():
    """Test division with valid non-zero divisor."""
    calc = Calculator()
    result = calc.divide(10, 2)
    assert result == 5.0
    assert isinstance(result, float)


def test_calculator_divide_by_zero_raises_error():
    """Test that dividing by zero raises appropriate exception."""
    calc = Calculator()
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calc.divide(10, 0)


class TestListOperations:
    """Test suite for list operations."""

    def test_list_append_increases_length(self):
        """Test that appending to list increases its length."""
        items: List[int] = [1, 2, 3]
        items.append(4)
        assert len(items) == 4
        assert items[-1] == 4

    def test_list_remove_decreases_length(self):
        """Test that removing from list decreases its length."""
        items: List[str] = ["apple", "banana", "cherry"]
        items.remove("banana")
        assert len(items) == 2
        assert "banana" not in items
