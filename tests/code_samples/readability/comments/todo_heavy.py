"""
Test fixture: Code with heavy TODO/FIXME comments.

This file should have a high TODO ratio (>40%).
"""

# TODO: Implement error handling for edge cases
def calculate_total(items):
    # FIXME: This doesn't handle negative prices correctly
    total = 0
    for item in items:
        # NOTE: Tax calculation is approximate
        total += item.price
    return total


# HACK: Temporary workaround for database connection issues
class DataProcessor:
    def __init__(self):
        # XXX: This needs proper configuration
        self.connection = None

    def process(self, data):
        # TODO: Add validation
        # FIXME: Memory leak here
        # BUG: Crashes with empty data
        return data


# This is a regular comment explaining the logic
# TODO: Refactor this entire module
# FIXME: Performance issues with large datasets
def expensive_operation(data):
    # Processing data...
    return data * 2
