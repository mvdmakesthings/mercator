"""Helper utilities for mixed language project."""


def format_output(value):
    """Format a value for display."""
    return f"Result: {value}"


class Logger:
    """Simple logging utility."""

    def __init__(self, name):
        """Initialize logger with a name."""
        self.name = name

    def log(self, message):
        """Log a message."""
        print(f"[{self.name}] {message}")

    def error(self, message):
        """Log an error message."""
        print(f"[{self.name}] ERROR: {message}")
