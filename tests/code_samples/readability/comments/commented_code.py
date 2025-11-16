"""
Test fixture: Code with commented-out code blocks.

This file should detect multiple lines of commented-out code.
"""

# This is a regular documentation comment
def active_function():
    """This function is actively used."""
    return 42


# def old_function():
#     """This function was removed."""
#     return calculate_value()
#
# def another_old_function(x, y):
#     result = x + y
#     return result * 2


class ActiveClass:
    """This class is in use."""

    def method(self):
        # This comment explains the logic below
        value = 100
        return value

    # def old_method(self):
    #     return self.value * 2

    # def deprecated_method(self, param):
    #     if param:
    #         return True
    #     return False


# class OldClass:
#     def __init__(self):
#         self.data = []
#
#     def process(self):
#         for item in self.data:
#             print(item)


# These lines look like code:
# x = calculate_total(items)
# result = process_data(input)
# if condition:
#     do_something()
