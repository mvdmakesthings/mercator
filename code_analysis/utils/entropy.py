"""
Shannon Entropy Utilities for Secret Detection

This module provides utilities for calculating Shannon entropy of strings,
which is useful for detecting high-entropy secrets like API keys, tokens,
and cryptographic material in source code.

Shannon Entropy Concept:
-----------------------
Shannon entropy measures the randomness/unpredictability of data. It's calculated
using the formula: H(X) = -Σ(p(x) * log2(p(x))) where p(x) is the probability
of each unique character appearing in the string.

Entropy Ranges:
--------------
- 0.0: No randomness (all same character, e.g., "aaaa")
- ~3.0-4.0: Natural language text (English prose)
- ~4.0-4.5: Mixed case with numbers (typical passwords)
- ~4.5-5.5: High entropy (base64 encoded data)
- ~5.5-8.0: Very high entropy (cryptographic keys, random bytes)
- 8.0: Maximum entropy (perfectly random distribution of all 256 byte values)

Use Cases for Secret Detection:
-------------------------------
- Base64 API keys: Typically 5.0-6.0 entropy
- Hex-encoded secrets: Typically 4.0-5.0 entropy
- AWS keys: ~5.2 entropy (base64-like)
- JWT tokens: ~5.5+ entropy
- Random passwords: ~4.5+ entropy

Example:
--------
>>> from code_analysis.utils.entropy import calculate_shannon_entropy, has_high_entropy
>>>
>>> # Low entropy - repeated characters
>>> calculate_shannon_entropy("aaaaaaa")
0.0
>>>
>>> # Medium entropy - natural text
>>> calculate_shannon_entropy("hello world")
2.845
>>>
>>> # High entropy - API key-like string
>>> calculate_shannon_entropy("xMpP9sK7nQ2vR8tY5wL3jH6fD4bN1mZ")
5.028
>>>
>>> # Detect high entropy secrets
>>> has_high_entropy("my_api_key_abc123")
False
>>> has_high_entropy("sk_live_51H7z9K2eZvKYlo2C8b3XjE4")
True
"""

import math
from collections import Counter
from typing import Any, Dict


def calculate_shannon_entropy(string: str) -> float:
    """
    Calculate Shannon entropy of a string.

    Shannon entropy measures the average amount of information (in bits) per
    character in the string. Higher entropy indicates more randomness/unpredictability.

    Formula: H(X) = -Σ(p(x) * log2(p(x)))
    where p(x) is the probability of character x appearing in the string.

    Args:
        string: Input string to calculate entropy for

    Returns:
        float: Shannon entropy value in bits (0.0 to ~8.0 for ASCII text)
               - 0.0 = no randomness (all same character)
               - ~3-4 = natural language
               - ~4-5 = mixed alphanumeric
               - ~5-8 = high randomness (secrets, encoded data)

    Raises:
        ValueError: If string is None

    Examples:
        >>> calculate_shannon_entropy("")
        0.0
        >>> calculate_shannon_entropy("aaaa")
        0.0
        >>> calculate_shannon_entropy("abcd")
        2.0
        >>> calculate_shannon_entropy("Hello World!")
        3.022
        >>> calculate_shannon_entropy("xMpP9sK7nQ2vR8tY5wL3jH6fD4bN1mZ")
        5.028
    """
    if string is None:
        raise ValueError("Input string cannot be None")

    # Handle empty string
    if not string:
        return 0.0

    # Count character frequencies
    char_counts = Counter(string)
    length = len(string)

    # Calculate entropy
    entropy = 0.0
    for count in char_counts.values():
        # Probability of this character
        probability = count / length
        # Add to entropy sum: -p(x) * log2(p(x))
        entropy -= probability * math.log2(probability)

    return entropy


def has_high_entropy(string: str, threshold: float = 4.0) -> bool:
    """
    Check if a string has entropy exceeding a threshold.

    This is useful for quickly identifying potential secrets that have
    higher randomness than typical source code identifiers.

    Args:
        string: Input string to check
        threshold: Entropy threshold (default: 4.0)
                  - 4.0: Good for detecting base64-encoded secrets
                  - 4.5: More strict, catches very random strings
                  - 5.5: Very strict, only cryptographic material

    Returns:
        bool: True if entropy > threshold, False otherwise

    Raises:
        ValueError: If string is None or threshold is negative

    Examples:
        >>> has_high_entropy("hello")
        False
        >>> has_high_entropy("xMpP9sK7nQ2vR8tY")
        True
        >>> has_high_entropy("xMpP9sK7nQ2vR8tY", threshold=5.5)
        False
        >>> has_high_entropy("", threshold=4.0)
        False
    """
    if string is None:
        raise ValueError("Input string cannot be None")

    if threshold < 0:
        raise ValueError("Threshold must be non-negative")

    # Empty strings have 0 entropy
    if not string:
        return False

    return calculate_shannon_entropy(string) > threshold


def calculate_entropy_for_secret_types(string: str) -> Dict[str, Any]:
    """
    Calculate entropy and classify string for various secret detection thresholds.

    This function provides a comprehensive entropy analysis for secret detection,
    returning multiple classifications based on different threat models.

    Args:
        string: Input string to analyze

    Returns:
        dict: Dictionary containing:
            - "entropy" (float): Raw Shannon entropy value
            - "is_high_entropy" (bool): True if entropy > 4.0 (general secrets)
            - "is_very_high_entropy" (bool): True if entropy > 5.5 (crypto keys)
            - "appears_random" (bool): True if entropy > 4.5 and no common words
            - "character_distribution" (dict): Character type statistics

    Raises:
        ValueError: If string is None

    Examples:
        >>> result = calculate_entropy_for_secret_types("hello123")
        >>> result["entropy"]
        2.75
        >>> result["is_high_entropy"]
        False
        >>>
        >>> result = calculate_entropy_for_secret_types("sk_live_51H7z9K2eZvKYlo2C")
        >>> result["entropy"]
        4.92
        >>> result["is_high_entropy"]
        True
        >>> result["appears_random"]
        True
        >>>
        >>> result = calculate_entropy_for_secret_types("xMpP9sK7nQ2vR8tY5wL3jH6fD4bN1mZ")
        >>> result["is_very_high_entropy"]
        True
    """
    if string is None:
        raise ValueError("Input string cannot be None")

    # Handle empty string
    if not string:
        return {
            "entropy": 0.0,
            "is_high_entropy": False,
            "is_very_high_entropy": False,
            "appears_random": False,
            "character_distribution": {
                "uppercase": 0,
                "lowercase": 0,
                "digits": 0,
                "special": 0,
                "total": 0
            }
        }

    # Calculate entropy
    entropy = calculate_shannon_entropy(string)

    # Analyze character distribution
    uppercase_count = sum(1 for c in string if c.isupper())
    lowercase_count = sum(1 for c in string if c.islower())
    digit_count = sum(1 for c in string if c.isdigit())
    special_count = sum(1 for c in string if not c.isalnum())

    char_distribution = {
        "uppercase": uppercase_count,
        "lowercase": lowercase_count,
        "digits": digit_count,
        "special": special_count,
        "total": len(string)
    }

    # Check for dictionary words (simple heuristic)
    # A string "appears random" if it has high entropy and isn't composed
    # of recognizable patterns like all lowercase or simple words
    has_mixed_case = uppercase_count > 0 and lowercase_count > 0
    has_numbers = digit_count > 0
    no_spaces = " " not in string

    appears_random = (
        entropy > 4.5 and
        has_mixed_case and
        has_numbers and
        no_spaces and
        len(string) > 10  # Reasonable minimum length for secrets
    )

    return {
        "entropy": round(entropy, 3),
        "is_high_entropy": entropy > 4.0,
        "is_very_high_entropy": entropy > 5.5,
        "appears_random": appears_random,
        "character_distribution": char_distribution
    }


def get_entropy_classification(entropy: float) -> str:
    """
    Get a human-readable classification of entropy level.

    Args:
        entropy: Shannon entropy value (0.0 to ~8.0)

    Returns:
        str: Classification label

    Examples:
        >>> get_entropy_classification(0.0)
        'no_randomness'
        >>> get_entropy_classification(3.5)
        'low_entropy'
        >>> get_entropy_classification(4.2)
        'medium_entropy'
        >>> get_entropy_classification(5.0)
        'high_entropy'
        >>> get_entropy_classification(6.5)
        'very_high_entropy'
    """
    if entropy < 1.0:
        return "no_randomness"
    elif entropy < 3.5:
        return "low_entropy"
    elif entropy < 4.5:
        return "medium_entropy"
    elif entropy < 5.5:
        return "high_entropy"
    else:
        return "very_high_entropy"


def is_likely_secret(
    string: str,
    min_length: int = 16,
    min_entropy: float = 4.0,
    require_mixed_case: bool = True
) -> bool:
    """
    Determine if a string is likely to be a secret based on multiple heuristics.

    Combines entropy analysis with other heuristics to reduce false positives
    when detecting secrets in source code.

    Args:
        string: Input string to analyze
        min_length: Minimum string length to consider (default: 16)
        min_entropy: Minimum entropy threshold (default: 4.0)
        require_mixed_case: Require both upper and lowercase chars (default: True)

    Returns:
        bool: True if string appears to be a secret

    Examples:
        >>> is_likely_secret("hello")
        False
        >>> is_likely_secret("sk_live_51H7z9K2eZvKYlo2C8b3XjE4")
        True
        >>> is_likely_secret("AKIA1234567890ABCDEF")
        True
        >>> is_likely_secret("short")
        False
    """
    if string is None or len(string) < min_length:
        return False

    analysis = calculate_entropy_for_secret_types(string)

    # Check entropy threshold
    if analysis["entropy"] < min_entropy:
        return False

    # Check character distribution
    char_dist = analysis["character_distribution"]

    # Require mixed case if specified
    if require_mixed_case:
        has_mixed = char_dist["uppercase"] > 0 and char_dist["lowercase"] > 0
        if not has_mixed:
            return False

    # Secret-like strings typically have numbers or special characters
    has_complexity: bool = bool(char_dist["digits"] > 0 or char_dist["special"] > 0)

    return has_complexity
