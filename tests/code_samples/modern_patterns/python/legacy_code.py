"""
Test fixture for legacy Python code without modern patterns.

Contains traditional Python patterns for comparison.
"""


class User:
    """Traditional class without @dataclass."""

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.roles = []


class Database:
    """Traditional database class."""

    def __init__(self, connection_string):
        self.connection_string = connection_string
        self.connection = None

    def connect(self):
        """Connect to database."""
        self.connection = create_connection(self.connection_string)

    def disconnect(self):
        """Disconnect from database."""
        if self.connection:
            self.connection.close()


def fetch_users(query):
    """Fetch users synchronously (no async)."""
    db = Database("localhost")
    db.connect()
    try:
        results = db.connection.execute(query)
        users = []
        for row in results:
            user = User(row["id"], row["username"], row["email"])
            users.append(user)
        return users
    finally:
        db.disconnect()


def filter_users(users, min_id):
    """Filter users with traditional loop (no comprehension)."""
    result = []
    for user in users:
        if user.user_id >= min_id:
            result.append(user)
    return result


def categorize_users(users):
    """Categorize users with traditional loop (no dict comprehension)."""
    categories = {}
    for user in users:
        for role in user.roles:
            if role not in categories:
                categories[role] = []
            categories[role].append(user)
    return categories


def get_unique_roles(users):
    """Extract unique roles with traditional approach (no set comprehension)."""
    roles = []
    for user in users:
        for role in user.roles:
            if role not in roles:
                roles.append(role)
    return roles


def process_file(filename):
    """Process file with traditional try/finally (no context manager)."""
    f = open(filename)
    try:
        content = f.read()
        lines = []
        for line in content.split("\n"):
            if line:
                lines.append(line.strip())
        return "\n".join(lines)
    finally:
        f.close()


def categorize_value(value):
    """Categorize value with if/elif (no pattern matching)."""
    if isinstance(value, int):
        if value < 0:
            return "negative integer"
        elif value == 0:
            return "zero"
        else:
            return "positive integer"
    elif isinstance(value, str):
        return "string"
    else:
        return "unknown"


def read_and_process(filename):
    """Read and process without walrus operator."""
    f = open(filename)
    try:
        line = f.readline()
        if line:
            result = process_line(line)
            return result
    finally:
        f.close()
    return None


def sum_squares(numbers):
    """Sum squares with traditional loop (no generator expression)."""
    total = 0
    for num in numbers:
        total += num ** 2
    return total


def batch_process(items):
    """Process batch synchronously (no async)."""
    results = []
    for item in items:
        result = process_item(item)
        results.append(result)
    return results


# PATTERN COUNT SUMMARY:
# - Async functions: 0
# - Dataclasses: 0
# - Pattern matching: 0
# - Walrus operators: 0
# - Context managers: 0
# - List comprehensions: 0
# - Dict comprehensions: 0
# - Set comprehensions: 0
# - Generator expressions: 0
#
# Total modern patterns: 0
# Total functions: 11
# Total classes: 2
# Modernization score: Should be very low (0-10)
