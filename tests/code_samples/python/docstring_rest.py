"""
Test fixture for reStructuredText (Sphinx) Python docstrings.

This file demonstrates reStructuredText docstring formatting for testing
the Python docstring parser. This format is commonly used with Sphinx
documentation generator.
"""

from typing import List, Optional, Union, Dict


def simple_function(name: str) -> str:
    """
    A simple function with reStructuredText docstring.

    :param name: The name to greet
    :type name: str
    :returns: A greeting message
    :rtype: str
    """
    return f"Hello, {name}!"


def function_with_types(count: int, items: List[str], flag: bool = False) -> dict:
    """
    Function demonstrating reST style with type annotations.

    :param count: Number of items to process
    :type count: int
    :param items: List of item names
    :type items: List[str]
    :param flag: Optional flag for processing mode
    :type flag: bool
    :returns: Dictionary containing processed results
    :rtype: dict
    :raises ValueError: If count is negative
    :raises TypeError: If items is not a list
    """
    if count < 0:
        raise ValueError("Count must be non-negative")
    if not isinstance(items, list):
        raise TypeError("Items must be a list")

    return {"count": count, "items": items[:count], "flag": flag}


def function_with_multiline(
    database_url: str,
    connection_timeout: int,
    retry_count: int = 3,
) -> dict:
    """
    Connect to a database with retry logic.

    This function establishes a connection to a database using the provided
    URL and handles connection failures with automatic retries.

    :param database_url: The full URL to the database including protocol,
        host, port, and database name
    :type database_url: str
    :param connection_timeout: Maximum time in seconds to wait for a
        connection attempt
    :type connection_timeout: int
    :param retry_count: Number of times to retry connection on failure
    :type retry_count: int
    :returns: Connection information including status and timing
    :rtype: dict
    :raises ConnectionError: If all connection attempts fail
    :raises ValueError: If database_url is invalid
    :raises TimeoutError: If connection_timeout is exceeded
    """
    return {"status": "connected", "url": database_url}


def calculate_sum(x: int, y: int) -> int:
    """
    Calculate the sum of two numbers.

    :param x: First number
    :param y: Second number
    :returns: The sum of x and y
    :rtype: int
    """
    return x + y


def process_data(
    data: List[str],
    transform: Optional[callable] = None,
    validate: bool = True,
) -> List[str]:
    """
    Process a list of data items with optional transformation.

    This function applies validation and optional transformation to each
    item in the input list.

    :param data: List of data items to process
    :type data: List[str]
    :param transform: Optional transformation function to apply to each item
    :type transform: callable or None
    :param validate: Whether to validate items before processing
    :type validate: bool
    :returns: List of processed data items
    :rtype: List[str]
    :raises ValueError: If validation fails for any item
    :raises TypeError: If transform is not callable
    """
    if transform and not callable(transform):
        raise TypeError("Transform must be callable")

    result = []
    for item in data:
        if validate and not item:
            raise ValueError("Empty items not allowed")
        processed = transform(item) if transform else item
        result.append(processed)

    return result


class DataProcessor:
    """
    A class for processing data with reStructuredText docstrings.

    This class demonstrates various reST documentation patterns including
    class-level, method, and property documentation.

    :param data: Initial data to process
    :type data: List[str]
    :param config: Optional configuration dictionary
    :type config: dict or None
    :raises ValueError: If data is empty
    """

    def __init__(self, data: List[str], config: Optional[dict] = None):
        """
        Initialize the DataProcessor.

        :param data: Initial data to process
        :type data: List[str]
        :param config: Optional configuration dictionary
        :type config: dict or None
        :raises ValueError: If data is empty
        """
        if not data:
            raise ValueError("Data cannot be empty")
        self.data = data
        self.config = config or {}

    def process(self, filters: List[str] = None) -> List[str]:
        """
        Process the data with optional filters.

        :param filters: List of filter expressions to apply
        :type filters: List[str] or None
        :returns: Processed data results
        :rtype: List[str]
        :raises RuntimeError: If processing fails
        """
        if filters:
            return [item for item in self.data if any(f in item for f in filters)]
        return self.data

    @property
    def item_count(self) -> int:
        """
        Get the number of items in the dataset.

        :returns: Number of items
        :rtype: int
        """
        return len(self.data)

    @staticmethod
    def validate_input(value: str) -> bool:
        """
        Validate input string.

        :param value: String to validate
        :type value: str
        :returns: True if valid, False otherwise
        :rtype: bool
        """
        return isinstance(value, str) and len(value) > 0

    def transform_items(
        self,
        transformers: List[callable],
        parallel: bool = False,
    ) -> List[str]:
        """
        Apply multiple transformations to data items.

        :param transformers: List of transformation functions to apply
        :type transformers: List[callable]
        :param parallel: Whether to apply transformations in parallel
        :type parallel: bool
        :returns: Transformed data items
        :rtype: List[str]
        :raises TypeError: If any transformer is not callable
        :raises RuntimeError: If transformation fails
        """
        for transformer in transformers:
            if not callable(transformer):
                raise TypeError("All transformers must be callable")

        result = self.data.copy()
        for transformer in transformers:
            result = [transformer(item) for item in result]

        return result


def function_with_union_types(
    value: Union[int, str, None],
    items: Optional[List[Dict[str, any]]] = None,
) -> Optional[str]:
    """
    Function with complex type annotations.

    :param value: A value that can be int, str, or None
    :type value: int or str or None
    :param items: Optional list of dictionaries
    :type items: List[dict] or None
    :returns: Processed string or None
    :rtype: str or None
    :raises TypeError: If value type is not supported
    """
    if value is None:
        return None
    return str(value)


def fetch_data(
    url: str,
    params: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 30,
) -> Dict[str, any]:
    """
    Fetch data from a URL with optional parameters.

    :param url: The URL to fetch data from
    :type url: str
    :param params: Optional query parameters
    :type params: dict or None
    :param headers: Optional HTTP headers
    :type headers: dict or None
    :param timeout: Request timeout in seconds
    :type timeout: int
    :returns: Response data as dictionary
    :rtype: dict
    :raises ConnectionError: If connection fails
    :raises TimeoutError: If request times out
    :raises ValueError: If URL is invalid
    """
    if not url:
        raise ValueError("URL cannot be empty")

    return {"url": url, "status": 200, "data": {}}


class ConfigManager:
    """
    Manages application configuration with reST docstrings.

    :param config_path: Path to configuration file
    :type config_path: str
    :param auto_reload: Whether to automatically reload config on changes
    :type auto_reload: bool
    """

    def __init__(self, config_path: str, auto_reload: bool = False):
        """
        Initialize ConfigManager.

        :param config_path: Path to configuration file
        :type config_path: str
        :param auto_reload: Whether to automatically reload config
        :type auto_reload: bool
        :raises FileNotFoundError: If config file doesn't exist
        """
        self.config_path = config_path
        self.auto_reload = auto_reload
        self._config = {}

    def get(self, key: str, default: any = None) -> any:
        """
        Get a configuration value by key.

        :param key: Configuration key
        :type key: str
        :param default: Default value if key not found
        :type default: any
        :returns: Configuration value or default
        :rtype: any
        """
        return self._config.get(key, default)

    def set(self, key: str, value: any) -> None:
        """
        Set a configuration value.

        :param key: Configuration key
        :type key: str
        :param value: Configuration value
        :type value: any
        :raises TypeError: If key is not a string
        """
        if not isinstance(key, str):
            raise TypeError("Key must be a string")
        self._config[key] = value

    def reload(self) -> bool:
        """
        Reload configuration from file.

        :returns: True if reload successful, False otherwise
        :rtype: bool
        :raises IOError: If file cannot be read
        """
        return True
