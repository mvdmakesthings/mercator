"""
Test fixture: Python code using mixed string formatting styles (~50-60% modern).

Mix of f-strings, .format(), and % formatting to test percentage calculation.
"""

name = "Alice"
age = 30
price = 19.99

# Modern f-string (1/10)
message1 = f"Hello {name}"

# Legacy % formatting (2/10)
message2 = "You are %d years old" % age

# Modern f-string (3/10)
message3 = f"Price: ${price}"

# .format() method (4/10)
message4 = "User: {}, Age: {}".format(name, age)

# Modern f-string (5/10)
message5 = f"Total: ${price * 1.1:.2f}"

# Legacy % formatting (6/10)
message6 = "Name: %s" % name

# .format() method (7/10)
message7 = "The total is ${:.2f}".format(price)

# Modern f-string (8/10)
message8 = f"Status: {'Active' if age >= 18 else 'Minor'}"

# Modern f-string (9/10)
message9 = f"Result: {calculate(5)}"

# Legacy % formatting (10/10)
message10 = "Final: %s - %d" % (name, age)

def calculate(x):
    return x * 2

# Expected: 5 f-strings out of 10 total = 50%
