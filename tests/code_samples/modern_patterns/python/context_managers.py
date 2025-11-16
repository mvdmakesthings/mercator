"""
Test fixture for context manager detection.

Contains various with statement patterns to validate detection.
"""
from contextlib import contextmanager
from typing import Generator


# Simple with statement
def read_file(filename: str):
    """Read file with context manager."""
    with open(filename) as f:
        return f.read()


# Multiple context managers
def process_files(input_file: str, output_file: str):
    """Process with multiple context managers."""
    with open(input_file) as fin, open(output_file, "w") as fout:
        content = fin.read()
        fout.write(content.upper())


# Nested with statements
def nested_context(file1: str, file2: str):
    """Nested context managers."""
    with open(file1) as f1:
        with open(file2) as f2:
            return f1.read() + f2.read()


# Custom context manager
@contextmanager
def database_connection(db_name: str) -> Generator:
    """Custom context manager for database."""
    conn = connect(db_name)
    try:
        yield conn
    finally:
        conn.close()


def use_custom_context(db_name: str):
    """Use custom context manager."""
    with database_connection(db_name) as conn:
        return conn.query("SELECT * FROM users")


# Context manager with exception handling
def safe_file_operation(filename: str):
    """Context manager with try/except."""
    try:
        with open(filename) as f:
            return process_data(f.read())
    except FileNotFoundError:
        return None


# Async context manager
async def async_context_example():
    """Async context manager."""
    async with async_resource() as resource:
        await resource.fetch()


# Context manager in loop
def batch_process(filenames: list):
    """Context manager in loop."""
    results = []
    for filename in filenames:
        with open(filename) as f:
            results.append(f.read())
    return results


# Traditional try/finally for contrast
def traditional_resource_handling(filename: str):
    """Traditional resource handling without context manager."""
    f = open(filename)
    try:
        return f.read()
    finally:
        f.close()


# Total with statements: 8
# (read_file: 1, process_files: 1, nested_context: 2,
#  use_custom_context: 1, safe_file_operation: 1,
#  async_context_example: 1, batch_process: 1, traditional: 0)
