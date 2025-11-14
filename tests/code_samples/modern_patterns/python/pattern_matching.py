"""
Test fixture for pattern matching detection (Python 3.10+).

Contains various match/case patterns to validate detection.
"""
from typing import Any


# Simple pattern matching
def classify_value(value: Any) -> str:
    """Classify value using pattern matching."""
    match value:
        case int():
            return "integer"
        case str():
            return "string"
        case _:
            return "unknown"


# Pattern matching with guards
def categorize_number(num: int) -> str:
    """Categorize number with guards."""
    match num:
        case n if n < 0:
            return "negative"
        case 0:
            return "zero"
        case n if n > 0:
            return "positive"


# Pattern matching with sequences
def process_point(point: tuple) -> str:
    """Process 2D/3D points."""
    match point:
        case (x, y):
            return f"2D point: ({x}, {y})"
        case (x, y, z):
            return f"3D point: ({x}, {y}, {z})"
        case _:
            return "invalid point"


# Pattern matching with dictionaries
def handle_command(command: dict) -> str:
    """Handle command dictionary."""
    match command:
        case {"action": "start", "target": target}:
            return f"Starting {target}"
        case {"action": "stop"}:
            return "Stopping"
        case _:
            return "Unknown command"


# Pattern matching with classes
def describe_shape(shape: Any) -> str:
    """Describe geometric shape."""
    match shape:
        case Circle(radius=r):
            return f"Circle with radius {r}"
        case Rectangle(width=w, height=h):
            return f"Rectangle {w}x{h}"
        case _:
            return "Unknown shape"


# Non-match control flow for contrast
def traditional_if(value: int) -> str:
    """Traditional if/elif/else."""
    if value < 0:
        return "negative"
    elif value == 0:
        return "zero"
    else:
        return "positive"


# Total match statements: 5
# Total if statements: 1
