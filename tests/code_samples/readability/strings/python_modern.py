"""
Test fixture: Python code using modern f-strings (100% modern).

All string formatting uses f-strings, which is the preferred Python 3.6+ approach.
"""

name = "Alice"
age = 30
price = 19.99

# Simple f-string interpolation
message = f"Hello {name}, you are {age} years old"

# F-string with expression
result = f"The total is ${price * 1.1:.2f}"

# F-string with method call
def calculate(x):
    return x * 2

output = f"Result: {calculate(5)}"

# Multi-line f-string
description = f"""
User: {name}
Age: {age}
Status: {'Active' if age >= 18 else 'Minor'}
"""

# F-string with format specifiers
formatted = f"Price: ${price:>10.2f}"

# F-string in conditional
status = f"Adult" if age >= 18 else f"Minor"
