"""
Complex AST structure for edge case testing.

This file has deeply nested structures to test AST traversal robustness.
"""


class OuterContainer:
    """Outer container with nested classes."""

    class MiddleContainer:
        """Middle level nested class."""

        class InnerContainer:
            """Innermost nested class."""

            def __init__(self, container_data):
                self.container_data = container_data

            def process_deeply_nested_data(self, input_values):
                """Process data with deep nesting."""
                result = []
                for outer_item in input_values:
                    if isinstance(outer_item, list):
                        for middle_item in outer_item:
                            if isinstance(middle_item, dict):
                                for key, inner_value in middle_item.items():
                                    if callable(inner_value):
                                        processed = inner_value(key)
                                        result.append(processed)
                return result


def complex_nested_function(primary_data):
    """Function with complex nested structures."""

    def first_level_closure(secondary_data):
        """First level of nested function."""

        def second_level_closure(tertiary_data):
            """Second level of nested function."""

            def third_level_closure(quaternary_data):
                """Third level of nested function."""
                return f"Processed: {quaternary_data}"

            return [third_level_closure(item) for item in tertiary_data]

        return [second_level_closure(item) for item in secondary_data]

    return first_level_closure(primary_data)


class DecoratorHeavyClass:
    """Class with multiple decorators and complex patterns."""

    @staticmethod
    def create_instance(factory_method):
        """Factory method with decorator."""
        return factory_method()

    @classmethod
    def from_configuration(cls, configuration_dict):
        """Create from configuration dictionary."""
        return cls(**configuration_dict)

    @property
    def computed_property(self):
        """Computed property with complex logic."""
        return sum([
            value * 2
            for value in range(10)
            if value % 2 == 0
        ])

    def method_with_comprehensions(self, input_list):
        """Method with nested comprehensions."""
        result = [
            {
                "key": key,
                "values": [
                    item * 2
                    for item in value_list
                    if item > 0
                ]
            }
            for key, value_list in enumerate(input_list)
            if len(value_list) > 0
        ]
        return result


def generator_function_complex(data_source):
    """Generator with complex yielding logic."""
    for outer_batch in data_source:
        for middle_item in outer_batch:
            if isinstance(middle_item, dict):
                for key, value in middle_item.items():
                    if value is not None:
                        yield f"{key}: {value}"


try:
    complex_lambda = lambda x: (
        lambda y: (
            lambda z: x + y + z
        )
    )

    nested_result = complex_lambda(1)(2)(3)
except Exception as error:
    error_message = f"Error in complex lambda: {error}"
