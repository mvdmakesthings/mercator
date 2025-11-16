"""
Mixed Quality Tests Example - Python
This file demonstrates a mix of good and bad test patterns.
Some tests are well-written while others contain various smells.
"""

import pytest
import time
import json
from typing import Dict, List, Optional


class ShoppingCart:
    """Shopping cart for testing."""

    def __init__(self):
        self.items: List[Dict[str, any]] = []

    def add_item(self, name: str, price: float, quantity: int = 1) -> None:
        if price <= 0:
            raise ValueError("Price must be positive")
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        self.items.append({
            "name": name,
            "price": price,
            "quantity": quantity
        })

    def get_total(self) -> float:
        return sum(item["price"] * item["quantity"] for item in self.items)

    def clear(self) -> None:
        self.items = []

    def remove_item(self, name: str) -> bool:
        for i, item in enumerate(self.items):
            if item["name"] == name:
                self.items.pop(i)
                return True
        return False


# GOOD: Well-written test with clear purpose and appropriate assertions
def test_add_item_to_cart():
    """Test adding a single item to cart."""
    cart = ShoppingCart()
    cart.add_item("Apple", 1.50, 3)

    assert len(cart.items) == 1
    assert cart.items[0]["name"] == "Apple"
    assert cart.items[0]["quantity"] == 3


# GOOD: Tests exception handling properly
def test_add_item_with_negative_price_raises_error():
    """Test that negative price raises ValueError."""
    cart = ShoppingCart()

    with pytest.raises(ValueError, match="Price must be positive"):
        cart.add_item("Invalid", -5.00)


# SMELL: No assertions - doesn't verify anything
def test_cart_initialization():
    """Test cart initialization."""
    cart = ShoppingCart()


# GOOD: Clear test of calculation logic
def test_calculate_total_with_multiple_items():
    """Test total calculation with multiple items."""
    cart = ShoppingCart()
    cart.add_item("Apple", 1.50, 2)
    cart.add_item("Banana", 0.75, 4)

    total = cart.get_total()
    assert total == 6.00  # (1.50 * 2) + (0.75 * 4)


# SMELL: Too many assertions (9)
def test_cart_operations_exhaustive():
    """Test cart operations exhaustively."""
    cart = ShoppingCart()

    # Adding items
    cart.add_item("Item1", 10.00, 1)
    assert len(cart.items) == 1
    assert cart.items[0]["name"] == "Item1"
    assert cart.items[0]["price"] == 10.00
    assert cart.items[0]["quantity"] == 1

    # Adding more
    cart.add_item("Item2", 5.00, 2)
    assert len(cart.items) == 2
    assert cart.get_total() == 20.00

    # Clearing
    cart.clear()
    assert len(cart.items) == 0
    assert cart.get_total() == 0.00


# SMELL: Conditional logic in test
def test_remove_item_with_conditional():
    """Test removing item from cart."""
    cart = ShoppingCart()
    cart.add_item("Apple", 1.50)

    # SMELL: Conditional logic makes test unclear
    if len(cart.items) > 0:
        result = cart.remove_item("Apple")
        assert result is True
    else:
        pytest.fail("Cart should have items")


# GOOD: Clean test of removal logic
def test_remove_existing_item_returns_true():
    """Test that removing existing item returns True."""
    cart = ShoppingCart()
    cart.add_item("Orange", 2.00)

    result = cart.remove_item("Orange")
    assert result is True
    assert len(cart.items) == 0


# SMELL: Sleep statement makes test slow
def test_cart_persistence_with_delay():
    """Test cart persistence after delay."""
    cart = ShoppingCart()
    cart.add_item("Delayed Item", 5.00)

    # SMELL: Unnecessary sleep
    time.sleep(1)

    assert len(cart.items) == 1


# GOOD: Tests edge case properly
def test_remove_nonexistent_item_returns_false():
    """Test that removing non-existent item returns False."""
    cart = ShoppingCart()

    result = cart.remove_item("NonExistent")
    assert result is False


# SMELL: Empty except block hides errors
def test_add_invalid_item_with_empty_except():
    """Test adding invalid item."""
    cart = ShoppingCart()

    # SMELL: Exception is silently ignored
    try:
        cart.add_item("Bad", -10.00)
        assert len(cart.items) == 0
    except ValueError:
        pass


# GOOD: Parameterized test for multiple scenarios
@pytest.mark.parametrize("name,price,quantity,expected_total", [
    ("Apple", 1.00, 1, 1.00),
    ("Banana", 0.50, 2, 1.00),
    ("Orange", 2.00, 3, 6.00),
])
def test_item_total_calculation(name: str, price: float, quantity: int, expected_total: float):
    """Test total calculation for various items."""
    cart = ShoppingCart()
    cart.add_item(name, price, quantity)

    assert cart.get_total() == expected_total


class TestShoppingCartAdvanced:
    """Advanced shopping cart tests with mixed quality."""

    # GOOD: Clear setup and focused test
    def test_clear_cart_removes_all_items(self):
        """Test that clear removes all items."""
        cart = ShoppingCart()
        cart.add_item("Item1", 5.00)
        cart.add_item("Item2", 10.00)

        cart.clear()
        assert len(cart.items) == 0

    # SMELL: Loop in test for assertions
    def test_multiple_items_with_loop(self):
        """Test adding multiple items."""
        cart = ShoppingCart()
        items = [("Apple", 1.00), ("Banana", 0.50), ("Orange", 2.00)]

        # SMELL: Loop makes it unclear which assertion failed
        for name, price in items:
            cart.add_item(name, price)

        for i, (name, _) in enumerate(items):
            assert cart.items[i]["name"] == name

    # GOOD: Tests boundary condition
    def test_cart_total_with_zero_items(self):
        """Test total calculation with empty cart."""
        cart = ShoppingCart()

        assert cart.get_total() == 0.00

    # SMELL: No assertions
    def test_add_many_items():
        """Test adding many items to cart."""
        cart = ShoppingCart()

        # Just adding items without verifying
        for i in range(10):
            cart.add_item(f"Item{i}", 1.00 * i)
