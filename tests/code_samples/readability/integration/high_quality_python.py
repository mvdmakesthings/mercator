"""
High-quality Python code example for readability testing.

This module demonstrates excellent code readability:
- Descriptive, well-named identifiers
- No TODO comments
- 100% f-string usage for formatting
- Clean, professional documentation
"""


class UserAccountManager:
    """Manages user account operations with comprehensive validation."""

    def __init__(self, database_connection):
        """Initialize the user account manager.

        Args:
            database_connection: Active database connection instance
        """
        self.database_connection = database_connection
        self.active_users = []

    def create_user_account(self, username, email_address, password_hash):
        """Create a new user account with validation.

        Args:
            username: Unique username for the account
            email_address: Valid email address for notifications
            password_hash: Hashed password for authentication

        Returns:
            Newly created user account object
        """
        if not self.validate_username(username):
            raise ValueError(f"Invalid username: {username}")

        if not self.validate_email_address(email_address):
            raise ValueError(f"Invalid email: {email_address}")

        user_account = {
            "username": username,
            "email": email_address,
            "password_hash": password_hash,
        }

        self.active_users.append(user_account)
        return user_account

    def validate_username(self, username):
        """Validate username meets requirements.

        Args:
            username: Username to validate

        Returns:
            True if valid, False otherwise
        """
        return len(username) >= 3 and username.isalnum()

    def validate_email_address(self, email_address):
        """Validate email address format.

        Args:
            email_address: Email to validate

        Returns:
            True if valid, False otherwise
        """
        return "@" in email_address and "." in email_address


def calculate_user_total_price(item_prices, discount_rate=0.0):
    """Calculate total price with optional discount.

    Args:
        item_prices: List of individual item prices
        discount_rate: Discount percentage (0.0 to 1.0)

    Returns:
        Final calculated price after discount
    """
    subtotal = sum(item_prices)
    discount_amount = subtotal * discount_rate
    final_price = subtotal - discount_amount
    return final_price


def generate_user_report(user_data, include_history=True):
    """Generate comprehensive user activity report.

    Args:
        user_data: Dictionary containing user information
        include_history: Whether to include activity history

    Returns:
        Formatted report string
    """
    username = user_data["username"]
    email = user_data["email"]
    account_created = user_data.get("created_at", "Unknown")

    report = f"User Report for {username}\n"
    report += f"Email: {email}\n"
    report += f"Account Created: {account_created}\n"

    if include_history:
        activity_count = len(user_data.get("activities", []))
        report += f"Total Activities: {activity_count}\n"

    return report
