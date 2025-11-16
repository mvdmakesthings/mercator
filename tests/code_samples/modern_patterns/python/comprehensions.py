"""
Test fixture for comprehension detection.

Contains various comprehension patterns to validate detection.
"""
from typing import Dict, List, Set


# List comprehensions
def list_comp_examples():
    """Various list comprehensions."""
    # Simple list comprehension
    squares = [x**2 for x in range(10)]

    # List comprehension with condition
    evens = [x for x in range(20) if x % 2 == 0]

    # Nested list comprehension
    matrix = [[i * j for j in range(5)] for i in range(5)]

    # List comprehension with multiple conditions
    filtered = [x for x in range(100) if x % 2 == 0 if x % 5 == 0]

    return squares, evens, matrix, filtered


# Dict comprehensions
def dict_comp_examples():
    """Various dict comprehensions."""
    # Simple dict comprehension
    squares_dict = {x: x**2 for x in range(10)}

    # Dict comprehension with condition
    even_squares = {x: x**2 for x in range(20) if x % 2 == 0}

    # Dict comprehension from two lists
    keys = ["a", "b", "c"]
    values = [1, 2, 3]
    mapping = {k: v for k, v in zip(keys, values)}

    return squares_dict, even_squares, mapping


# Set comprehensions
def set_comp_examples():
    """Various set comprehensions."""
    # Simple set comprehension
    unique_squares = {x**2 for x in range(10)}

    # Set comprehension with condition
    even_set = {x for x in range(20) if x % 2 == 0}

    # Set comprehension with transformation
    lowercase_words = {word.lower() for word in ["Hello", "WORLD", "Python"]}

    return unique_squares, even_set, lowercase_words


# Generator expressions
def generator_examples():
    """Various generator expressions."""
    # Simple generator expression
    squares_gen = (x**2 for x in range(1000000))

    # Generator with condition
    evens_gen = (x for x in range(1000) if x % 2 == 0)

    # Generator for sum
    total = sum(x**2 for x in range(100))

    # Generator in function call
    max_value = max(x for x in range(50) if x % 3 == 0)

    return squares_gen, evens_gen, total, max_value


# Complex nested comprehensions
def complex_comprehensions():
    """Complex nested comprehensions."""
    # Nested list comprehension with multiple conditions
    result = [
        [y for y in range(x) if y % 2 == 0]
        for x in range(10)
        if x > 5
    ]

    # Dict comprehension with nested structure
    nested_dict = {
        x: [y for y in range(x)]
        for x in range(5)
        if x > 0
    }

    return result, nested_dict


# Traditional loops for contrast
def traditional_loops():
    """Traditional for loops without comprehensions."""
    # Traditional list building
    squares = []
    for x in range(10):
        squares.append(x**2)

    # Traditional dict building
    mapping = {}
    for i, value in enumerate(["a", "b", "c"]):
        mapping[value] = i

    return squares, mapping


# Total comprehensions: 18
# List comprehensions: 7 (list_comp_examples: 4, complex_comprehensions: 2, nested_dict: 1)
# Dict comprehensions: 5 (dict_comp_examples: 3, complex_comprehensions: 1, nested: 1)
# Set comprehensions: 3 (set_comp_examples: 3)
# Generator expressions: 4 (generator_examples: 4)
# Traditional loops: 2
