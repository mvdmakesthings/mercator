"""
Test fixture: Code with high-quality documentation comments.

This file should have zero action items and no commented-out code.
All comments are explanatory and add value.
"""

# Calculate the total price including tax and discounts
# The function handles edge cases like negative prices by clamping to zero
def calculate_total(items, tax_rate, discount_percent):
    """
    Calculate total price with tax and discount.

    This implementation ensures non-negative totals and applies
    discount before tax as per accounting standards.
    """
    # Validate inputs to prevent invalid calculations
    if not items:
        return 0.0

    # Sum all item prices, ignoring negative values
    subtotal = sum(max(0, item.price) for item in items)

    # Apply discount percentage (converted from percentage to decimal)
    discount_amount = subtotal * (discount_percent / 100)
    subtotal_after_discount = subtotal - discount_amount

    # Calculate tax on discounted amount
    tax_amount = subtotal_after_discount * tax_rate

    # Return final total
    return subtotal_after_discount + tax_amount


class ShoppingCart:
    """
    Shopping cart that manages items and calculates totals.

    Supports adding/removing items, applying discounts, and
    calculating final totals with tax.
    """

    def __init__(self):
        # Initialize empty cart with no items
        self.items = []
        self.discount_percent = 0

    def add_item(self, item):
        """Add an item to the cart if it's valid."""
        # Only add items with positive prices
        if item.price > 0:
            self.items.append(item)

    def remove_item(self, item):
        """Remove an item from the cart if present."""
        # Use try-except to handle item not in list
        try:
            self.items.remove(item)
        except ValueError:
            # Item wasn't in cart, ignore silently
            pass

    def apply_discount(self, percent):
        """Apply a discount percentage to the cart."""
        # Clamp discount between 0 and 100 percent
        self.discount_percent = max(0, min(100, percent))
