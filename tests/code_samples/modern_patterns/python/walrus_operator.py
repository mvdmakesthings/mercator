"""
Test fixture for walrus operator detection (Python 3.8+).

Contains various assignment expression patterns to validate detection.
"""
import re
from typing import List, Optional


# Walrus in if condition
def process_file(filename: str):
    """Process file with walrus operator."""
    if (line := read_line(filename)):
        print(f"Read: {line}")


# Walrus in while loop
def read_chunks(file_handle):
    """Read chunks using walrus operator."""
    while (chunk := file_handle.read(1024)):
        process_chunk(chunk)


# Walrus in list comprehension
def get_matching_lines(lines: List[str], pattern: str) -> List[re.Match]:
    """Find matches using walrus operator."""
    return [match for line in lines if (match := re.search(pattern, line))]


# Walrus in nested expression
def complex_walrus(data: dict) -> Optional[str]:
    """Complex walrus usage."""
    if (value := data.get("key")) and (processed := process(value)):
        return processed
    return None


# Walrus with function call
def validate_input(user_input: str) -> bool:
    """Validate input with walrus."""
    if (cleaned := user_input.strip()) and len(cleaned) > 0:
        return True
    return False


# Multiple walrus operators
def multi_walrus(items: List[int]) -> tuple:
    """Multiple walrus operators in one function."""
    if (total := sum(items)) > 100 and (avg := total / len(items)) > 10:
        return (total, avg)
    return (0, 0)


# Walrus in match expression (combining patterns)
def walrus_in_match(data: dict) -> str:
    """Walrus inside match statement."""
    match data:
        case {"value": v} if (processed := transform(v)):
            return processed
        case _:
            return "no match"


# Traditional assignment for contrast
def traditional_assignment(x: int) -> int:
    """Traditional assignment without walrus."""
    result = x * 2
    if result > 10:
        return result
    return 0


# Total walrus operators: 10
# (process_file: 1, read_chunks: 1, get_matching_lines: 1,
#  complex_walrus: 2, validate_input: 1, multi_walrus: 2,
#  walrus_in_match: 1, traditional: 0)
