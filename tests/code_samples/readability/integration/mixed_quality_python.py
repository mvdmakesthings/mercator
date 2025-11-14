"""
Mixed quality Python code for readability testing.

This module has realistic mix of good and poor practices:
- Some good names, some abbreviated
- A few TODO comments (not excessive)
- Mix of f-strings and .format()
"""


class DataProcessor:  # Good: PascalCase
    """Process data from various sources."""

    def __init__(self, src):  # Poor: abbreviated 'src'
        """Initialize processor with data source."""
        self.data_source = src
        self.processed_items = []
        self.cfg = {}  # Poor: abbreviated 'cfg'

    def process_items(self, items):  # Good: descriptive name
        """Process a list of items with validation.

        TODO: Add batch processing support
        """
        for item in items:
            if self.validate_item(item):
                processed = self.transform_item(item)
                self.processed_items.append(processed)

        return self.processed_items

    def validate_item(self, item):  # Good: clear purpose
        """Validate item meets requirements."""
        return item is not None and len(str(item)) > 0

    def transform_item(self, item):  # Good: descriptive
        """Transform item to standard format."""
        # Using f-string (modern)
        return f"processed_{item}"


def calculate_statistics(data_values):  # Good: descriptive
    """Calculate basic statistics from data.

    FIXME: Handle empty lists properly
    """
    if not data_values:
        return {}

    total = sum(data_values)
    count = len(data_values)
    average = total / count

    # Using .format() (acceptable but not ideal)
    summary = "Total: {}, Average: {:.2f}".format(total, average)

    return {
        "total": total,
        "average": average,
        "summary": summary
    }


def gen_report(usr, items):  # Poor: abbreviated function name and parameter
    """Generate report for user."""
    user_name = usr["name"]  # Good: descriptive variable
    cnt = len(items)  # Poor: abbreviated 'cnt'

    # Using f-string (modern)
    header = f"Report for {user_name}"

    # Using % formatting (legacy)
    details = "Total items: %d" % cnt

    return f"{header}\n{details}"


class cfg_manager:  # Poor: lowercase class name, abbreviated
    """Manage application configuration."""

    def load_config(self, file_path):  # Good: descriptive
        """Load configuration from file."""
        # Simulated loading
        config_data = {"setting": "value"}
        return config_data

    def get(self, key):  # Poor: too generic
        """Get configuration value."""
        return self.cfg.get(key)


# Some reasonable variable names
max_retries = 3  # Good: clear purpose
timeout_seconds = 30  # Good: includes unit
db_connection = None  # Good but could be 'database_connection'

# Some poor variable names
tmp = []  # Poor: temporary variable
buf = ""  # Poor: abbreviation
n = 10  # Poor: single letter (outside loop)
