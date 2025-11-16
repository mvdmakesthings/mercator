"""
Test fixture: Realistic mix of comment types.

Contains:
- Some TODO/FIXME markers
- Some commented-out code
- Some quality documentation
"""

# This function needs optimization for large datasets
def process_batch(items):
    """Process a batch of items."""
    # TODO: Add parallel processing support
    results = []

    for item in items:
        # Apply transformation to each item
        result = transform(item)
        results.append(result)

    return results


# def old_transform(item):
#     return item * 2


def transform(item):
    """Transform an item using the current algorithm."""
    # FIXME: Handle None values properly
    if item is None:
        return 0

    # Calculate the transformed value
    # Formula based on business requirements from ticket #1234
    return item.value * 1.5


class DataValidator:
    """Validates data before processing."""

    def validate(self, data):
        # Check for required fields
        if not data:
            return False

        # NOTE: Add more validation rules here
        return True

    # def old_validate(self, data):
    #     return len(data) > 0


# Helper function to format output
def format_output(data):
    """Format data for display."""
    return str(data)
