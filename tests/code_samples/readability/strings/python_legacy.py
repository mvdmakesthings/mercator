"""
Test fixture: Python code using legacy % formatting (0% modern).

All string formatting uses old-style % operator, which should be avoided
in favor of f-strings.
"""

name = "Alice"
age = 30
price = 19.99

# Simple % formatting
message = "Hello %s, you are %d years old" % (name, age)

# % formatting with precision
result = "The total is $%.2f" % (price * 1.1)

# % formatting with expression
def calculate(x):
    return x * 2

output = "Result: %d" % calculate(5)

# % formatting with named parameters
description = "User: %(name)s, Age: %(age)d" % {"name": name, "age": age}

# % formatting with width specifier
formatted = "Price: $%10.2f" % price

# % formatting in conditional
status = "Adult: %s" % (age >= 18) if age >= 18 else "Minor: %s" % (age < 18)
