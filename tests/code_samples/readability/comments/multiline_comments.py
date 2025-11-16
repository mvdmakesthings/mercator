"""
Test fixture: Multi-line comment handling.

This file tests parsing of block comments and multi-line docstrings.
"""

def function_with_docstring():
    """
    This is a multi-line docstring.

    It spans multiple lines and should be counted
    as multiple comment lines.

    TODO: Add more parameters
    """
    pass


def another_function():
    '''
    Another multi-line docstring using single quotes.

    FIXME: This needs better error handling
    NOTE: Remember to update the tests
    '''
    return 42


"""
Module-level multi-line comment.

This explains the entire module's purpose and
should be counted as multiple comment lines.

BUG: There's an issue with initialization
"""


class ExampleClass:
    """
    Class with extensive documentation.

    This class demonstrates proper documentation
    practices with detailed explanations.

    HACK: Using workaround for legacy compatibility
    """

    def method(self):
        """Single-line docstring."""
        # TODO: Implement this method
        pass

    def complex_method(self):
        """
        Method with complex logic.

        XXX: This is overly complicated
        FIXME: Refactor into smaller methods
        """
        # Multi-line regular comment:
        # This explains the algorithm step by step
        # ensuring future maintainers understand
        # the approach used here
        return True
