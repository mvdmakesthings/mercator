"""
Test fixture for good identifier quality.

This module contains well-named identifiers that should score high (>80)
on the identifier quality metric.

Good practices demonstrated:
- Descriptive function names (4-20 characters)
- Meaningful variable names
- Proper PascalCase for classes
- Proper snake_case for functions/variables
"""


class UserAccountManager:
    """Manages user account operations."""

    def __init__(self, database_connection):
        self.database = database_connection
        self.user_cache = {}

    def create_user_account(self, username, email_address, password_hash):
        """Create a new user account with validation."""
        user_record = {
            'username': username,
            'email': email_address,
            'password': password_hash,
            'created_at': self.get_current_timestamp()
        }
        return self.database.insert('users', user_record)

    def validate_email_address(self, email_address):
        """Validate email format and domain."""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return self.matches_pattern(email_pattern, email_address)

    def get_current_timestamp(self):
        """Get current UTC timestamp."""
        import datetime
        return datetime.datetime.utcnow()

    def matches_pattern(self, pattern_string, test_string):
        """Check if string matches regex pattern."""
        import re
        return bool(re.match(pattern_string, test_string))


class ShoppingCartCalculator:
    """Calculate shopping cart totals with tax and discounts."""

    def calculate_user_total_price(self, cart_items, tax_rate, discount_code):
        """Calculate final price including tax and discounts."""
        subtotal_amount = self.calculate_subtotal(cart_items)
        discount_amount = self.apply_discount_code(subtotal_amount, discount_code)
        taxable_amount = subtotal_amount - discount_amount
        total_tax = taxable_amount * tax_rate
        final_total = taxable_amount + total_tax
        return final_total

    def calculate_subtotal(self, cart_items):
        """Calculate sum of all item prices."""
        item_total = 0
        for cart_item in cart_items:
            item_price = cart_item['price']
            item_quantity = cart_item['quantity']
            item_total += item_price * item_quantity
        return item_total

    def apply_discount_code(self, subtotal_amount, discount_code):
        """Apply discount code and return discount amount."""
        discount_rate = self.lookup_discount_rate(discount_code)
        discount_amount = subtotal_amount * discount_rate
        return discount_amount

    def lookup_discount_rate(self, discount_code):
        """Look up discount rate from code."""
        discount_table = {
            'SAVE10': 0.10,
            'SAVE20': 0.20,
            'SUMMER25': 0.25
        }
        return discount_table.get(discount_code, 0.0)


def validate_user_credentials(username, password_hash):
    """Validate user credentials against database."""
    user_record = fetch_user_from_database(username)
    stored_password = user_record.get('password_hash')
    return stored_password == password_hash


def fetch_user_from_database(username):
    """Fetch user record from database."""
    return {'username': username, 'password_hash': 'hashed_value'}


def send_welcome_email(recipient_address, user_full_name):
    """Send welcome email to new user."""
    email_subject = 'Welcome to our service!'
    email_body = f'Hello {user_full_name}, thank you for joining us.'
    return send_email(recipient_address, email_subject, email_body)


def send_email(recipient_address, subject_line, message_body):
    """Send email via SMTP."""
    print(f'Sending email to {recipient_address}: {subject_line}')
    return True
