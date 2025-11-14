"""Untyped Python code (legacy style) with 0% type coverage.

This module represents legacy Python code written before type hints
were commonly adopted. No type annotations are present on any
functions, methods, or parameters.

Type Safety Metrics:
- Functions with type hints: 0/4 (0%)
- Parameters with type hints: 0/8 (0%)
- Return type hints: 0/4 (0%)
- Overall coverage: 0%
"""


def legacy_function(data, options):
    """Process data with options dictionary.

    Args:
        data: Data to process (untyped)
        options: Configuration options (untyped)

    Returns:
        Processed result (untyped)
    """
    return process_data(data, options)


def process_data(data, config):
    """Internal data processing function.

    Args:
        data: Raw input data
        config: Configuration dictionary

    Returns:
        Processed output
    """
    result = []
    for item in data:
        result.append(item)
    return result


def validate_input(input_value, rules):
    """Validate input against rules.

    Args:
        input_value: Value to validate
        rules: Validation rules

    Returns:
        Validation result
    """
    for rule in rules:
        if not rule(input_value):
            return False
    return True


class OldClass:
    """Legacy class without type annotations."""

    def __init__(self, name, value):
        """Initialize instance.

        Args:
            name: Object name
            value: Object value
        """
        self.name = name
        self.value = value

    def method(self, x, y):
        """Perform operation on two values.

        Args:
            x: First value
            y: Second value

        Returns:
            Result of operation
        """
        return x + y

    def process(self, items):
        """Process a collection of items.

        Args:
            items: Items to process

        Returns:
            Processed items
        """
        processed = []
        for item in items:
            processed.append(self.transform(item))
        return processed

    def transform(self, item):
        """Transform a single item.

        Args:
            item: Item to transform

        Returns:
            Transformed item
        """
        return item * 2
