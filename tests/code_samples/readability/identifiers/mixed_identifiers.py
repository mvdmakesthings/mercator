"""
Test fixture for mixed identifier quality.

This module contains a realistic mix of good and poor identifiers
that should score moderately (50-70) on the identifier quality metric.

Mixed practices:
- Some good descriptive names
- Some poor abbreviations
- Some appropriate short names in loops
- Mix of naming styles
"""


class DataProcessor:
    """Decent class name."""

    def __init__(self, cfg, database_connection):
        self.cfg = cfg  # Abbreviation
        self.database = database_connection  # Good name
        self.tmp_cache = []  # Prefix with abbreviation

    def process_user_data(self, usr, email_address):
        """Mix of abbreviated and descriptive params."""
        user_record = self.fetch_user(usr)
        validated_email = self.validate_email(email_address)
        return {'user': user_record, 'email': validated_email}

    def fetch_user(self, usr):
        """Abbreviated parameter."""
        return self.database.get('users', usr)

    def validate_email(self, email_address):
        """Good parameter name."""
        return '@' in email_address and '.' in email_address


class Mgr:
    """Abbreviated class name."""

    def __init__(self, configuration_manager):
        self.config = configuration_manager
        self.tmp = None

    def get_setting(self, key_name):
        """Good function and parameter name."""
        return self.config.get(key_name)

    def proc(self, data):
        """Abbreviated function name."""
        result = self.process_data(data)
        return result

    def process_data(self, data):
        """Good function name."""
        processed = data.copy()
        processed['timestamp'] = self.get_current_time()
        return processed

    def get_current_time(self):
        """Good function name."""
        import time
        return time.time()


def calculate_total(items, tax_rate):
    """Good function and parameter names."""
    subtotal = 0
    for item in items:
        price = item.get('price', 0)
        quantity = item.get('quantity', 1)
        subtotal += price * quantity

    tax = subtotal * tax_rate
    total = subtotal + tax
    return total


def proc_usr(u):
    """Abbreviated function and parameter."""
    usr_data = get_user_data(u)
    return usr_data


def get_user_data(user_id):
    """Good function and parameter name."""
    return {'id': user_id, 'name': 'John Doe'}


def validate_input(s):
    """Abbreviated parameter name."""
    if not s:
        return False
    return len(s) > 0


def send_notification(recipient_email, msg):
    """Mix of good and abbreviated names."""
    subject = 'Notification'
    body = msg
    return send_email(recipient_email, subject, body)


def send_email(recipient_address, subject_line, message_body):
    """All good parameter names."""
    print(f'Sending to {recipient_address}')
    return True


def arr_filter(a, predicate_function):
    """Abbreviated param with good param."""
    filtered = []
    for item in a:
        if predicate_function(item):
            filtered.append(item)
    return filtered
