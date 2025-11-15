"""
Conditional Logic in Tests Example - Python
This file demonstrates test smell: conditional logic in tests.
Tests should have deterministic, linear execution paths.
If/else, loops, and other control flow make tests harder to understand
and can hide bugs or create flaky tests.
"""

import pytest
import platform
from typing import List, Optional


class Calculator:
    """Simple calculator for testing."""

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ValueError("Division by zero")
        return a / b

    def process_batch(self, numbers: List[int]) -> List[int]:
        return [n * 2 for n in numbers]


def test_divide_with_conditional_check():
    """Test division - SMELL: Uses conditional logic."""
    calc = Calculator()

    # SMELL: Conditional logic in test makes it non-deterministic
    if platform.system() == "Windows":
        result = calc.divide(10, 2)
        assert result == 5.0
    else:
        result = calc.divide(20, 4)
        assert result == 5.0


def test_batch_processing_with_loop():
    """Test batch processing - SMELL: Uses loop for assertions."""
    calc = Calculator()
    numbers = [1, 2, 3, 4, 5]
    results = calc.process_batch(numbers)

    # SMELL: Loop makes it unclear which assertion failed
    for i, num in enumerate(numbers):
        assert results[i] == num * 2


def test_value_validation_with_conditionals():
    """Test value validation - SMELL: Multiple conditional branches."""
    value: Optional[int] = 42

    # SMELL: Conditional logic creates multiple test paths
    if value is not None:
        if value > 0:
            assert value == 42
        else:
            assert value < 0
    else:
        pytest.fail("Value should not be None")


def test_string_processing_with_try_except():
    """Test string processing - SMELL: Try/except in test."""
    text = "hello world"

    # SMELL: Exception handling in test hides potential issues
    try:
        result = text.upper()
        assert result == "HELLO WORLD"
    except AttributeError:
        # This might hide real bugs
        pytest.fail("String should have upper() method")


class TestWithConditionalLogic:
    """Test suite with various conditional logic smells."""

    def test_list_processing_with_filter(self):
        """Test list processing - SMELL: Complex filtering logic."""
        numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

        # SMELL: Complex logic that should be in production code, not tests
        evens = []
        for num in numbers:
            if num % 2 == 0:
                evens.append(num)

        assert len(evens) == 5
        assert all(n % 2 == 0 for n in evens)

    def test_environment_dependent_behavior(self):
        """Test behavior - SMELL: Environment-dependent logic."""
        import os

        # SMELL: Test behavior changes based on environment
        if os.getenv("DEBUG_MODE") == "true":
            expected_value = "debug"
        else:
            expected_value = "production"

        # This makes the test non-reproducible
        assert expected_value in ["debug", "production"]

    def test_with_nested_conditionals(self):
        """Test with nested conditions - SMELL: Complex control flow."""
        data = {"status": "success", "code": 200}

        # SMELL: Nested conditionals make test hard to follow
        if "status" in data:
            if data["status"] == "success":
                if "code" in data:
                    assert data["code"] == 200
                else:
                    pytest.fail("Missing code")
            else:
                pytest.fail("Status should be success")
        else:
            pytest.fail("Missing status")

    def test_with_while_loop():
        """Test with while loop - SMELL: Loop in test."""
        counter = 0
        result = []

        # SMELL: While loop makes test execution unpredictable
        while counter < 5:
            result.append(counter * 2)
            counter += 1

        assert len(result) == 5
        assert result[0] == 0

    def test_with_list_comprehension_conditional():
        """Test with conditional comprehension - SMELL: Complex logic."""
        numbers = list(range(20))

        # SMELL: Complex filtering logic in test
        filtered = [n for n in numbers if n > 5 and n < 15 and n % 2 == 0]

        assert len(filtered) > 0
        assert all(n > 5 for n in filtered)
        assert all(n < 15 for n in filtered)
