"""
Test fixture for Google-style Python docstrings.

This file demonstrates Google-style docstring formatting for testing
the Python docstring parser.
"""

from typing import List, Optional, Union


def simple_function(name: str) -> str:
    """
    A simple function with Google-style docstring.

    Args:
        name: The name to greet

    Returns:
        A greeting message
    """
    return f"Hello, {name}!"


def function_with_types(count: int, items: List[str], flag: bool = False) -> dict:
    """
    Function demonstrating Google-style with type annotations.

    Args:
        count (int): Number of items to process
        items (List[str]): List of item names
        flag (bool): Optional flag for processing mode

    Returns:
        dict: Dictionary containing processed results

    Raises:
        ValueError: If count is negative
        TypeError: If items is not a list
    """
    if count < 0:
        raise ValueError("Count must be non-negative")
    if not isinstance(items, list):
        raise TypeError("Items must be a list")

    return {"count": count, "items": items[:count], "flag": flag}


def function_with_examples(x: int, y: int) -> int:
    """
    Calculate the sum of two numbers.

    Args:
        x: First number
        y: Second number

    Returns:
        The sum of x and y

    Example:
        >>> function_with_examples(2, 3)
        5
        >>> function_with_examples(10, -5)
        5
    """
    return x + y


def function_multiline_descriptions(
    database_url: str,
    connection_timeout: int,
    retry_count: int = 3,
) -> dict:
    """
    Connect to a database with retry logic.

    This function establishes a connection to a database using the provided
    URL and handles connection failures with automatic retries.

    Args:
        database_url (str): The full URL to the database including protocol,
            host, port, and database name. Must be a valid connection string.
        connection_timeout (int): Maximum time in seconds to wait for a
            connection attempt before timing out. Should be positive.
        retry_count (int): Number of times to retry connection on failure.
            Defaults to 3. Set to 0 to disable retries.

    Returns:
        dict: Connection information including status, connection object,
            and timing information.

    Raises:
        ConnectionError: If all connection attempts fail after retries
        ValueError: If database_url is empty or invalid
        TimeoutError: If connection_timeout is exceeded

    Example:
        >>> result = function_multiline_descriptions(
        ...     "postgresql://localhost:5432/mydb",
        ...     timeout=30
        ... )
        >>> result['status']
        'connected'

    Note:
        This function blocks until connection succeeds or all retries
        are exhausted. Consider using async version for non-blocking IO.

    Warning:
        Connection credentials should never be hardcoded. Use environment
        variables or secure configuration management.
    """
    return {"status": "connected", "url": database_url}


class DataProcessor:
    """
    A class for processing data with Google-style docstrings.

    This class demonstrates various Google-style documentation patterns
    including class-level, method, and property documentation.

    Attributes:
        data: The data to be processed
        config: Configuration dictionary
    """

    def __init__(self, data: List[str], config: Optional[dict] = None):
        """
        Initialize the DataProcessor.

        Args:
            data (List[str]): Initial data to process
            config (dict): Optional configuration dictionary

        Raises:
            ValueError: If data is empty
        """
        if not data:
            raise ValueError("Data cannot be empty")
        self.data = data
        self.config = config or {}

    def process(self, filters: List[str] = None) -> List[str]:
        """
        Process the data with optional filters.

        Args:
            filters: List of filter expressions to apply

        Returns:
            List[str]: Processed data results

        Raises:
            RuntimeError: If processing fails
        """
        if filters:
            return [item for item in self.data if any(f in item for f in filters)]
        return self.data

    @property
    def item_count(self) -> int:
        """
        Get the number of items in the dataset.

        Returns:
            int: Number of items
        """
        return len(self.data)

    @staticmethod
    def validate_input(value: str) -> bool:
        """
        Validate input string.

        Args:
            value (str): String to validate

        Returns:
            bool: True if valid, False otherwise
        """
        return isinstance(value, str) and len(value) > 0


def function_with_union_types(
    value: Union[int, str, None],
    items: Optional[List[dict]] = None,
) -> Optional[str]:
    """
    Function with complex type annotations.

    Args:
        value (Union[int, str, None]): A value that can be int, str, or None
        items (Optional[List[dict]]): Optional list of dictionaries

    Returns:
        Optional[str]: Processed string or None

    Raises:
        TypeError: If value type is not supported
    """
    if value is None:
        return None
    return str(value)
