"""
Test fixture for NumPy-style Python docstrings.

This file demonstrates NumPy-style docstring formatting for testing
the Python docstring parser.
"""

from typing import List, Optional, Tuple
import numpy as np


def simple_function(name: str) -> str:
    """
    A simple function with NumPy-style docstring.

    Parameters
    ----------
    name : str
        The name to greet

    Returns
    -------
    str
        A greeting message
    """
    return f"Hello, {name}!"


def function_with_types(count: int, items: List[str], flag: bool = False) -> dict:
    """
    Function demonstrating NumPy-style with type annotations.

    Parameters
    ----------
    count : int
        Number of items to process
    items : List[str]
        List of item names
    flag : bool, optional
        Optional flag for processing mode

    Returns
    -------
    dict
        Dictionary containing processed results with keys:
        - count: Number of items processed
        - items: List of processed items
        - flag: Processing mode flag

    Raises
    ------
    ValueError
        If count is negative
    TypeError
        If items is not a list
    """
    if count < 0:
        raise ValueError("Count must be non-negative")
    if not isinstance(items, list):
        raise TypeError("Items must be a list")

    return {"count": count, "items": items[:count], "flag": flag}


def calculate_statistics(data: np.ndarray, axis: int = 0) -> Tuple[float, float]:
    """
    Calculate mean and standard deviation of array data.

    This function computes statistical measures along a specified axis
    of a NumPy array.

    Parameters
    ----------
    data : np.ndarray
        Input array containing numerical data. Can be multi-dimensional.
    axis : int, optional
        Axis along which statistics are computed. Default is 0.

    Returns
    -------
    mean : float
        The arithmetic mean of the data
    std : float
        The standard deviation of the data

    Raises
    ------
    ValueError
        If data is empty or axis is out of bounds

    Examples
    --------
    >>> import numpy as np
    >>> data = np.array([1, 2, 3, 4, 5])
    >>> mean, std = calculate_statistics(data)
    >>> mean
    3.0

    Notes
    -----
    Uses NumPy's implementation which provides good numerical stability.
    For very large datasets, consider using online algorithms.

    See Also
    --------
    numpy.mean : Compute the arithmetic mean
    numpy.std : Compute the standard deviation
    """
    return np.mean(data, axis=axis), np.std(data, axis=axis)


def matrix_multiply(a: np.ndarray, b: np.ndarray, transpose_b: bool = False) -> np.ndarray:
    """
    Multiply two matrices with optional transpose.

    Performs matrix multiplication with optional transposition of the second
    matrix. This is commonly used in linear algebra operations.

    Parameters
    ----------
    a : np.ndarray
        First matrix with shape (m, n)
    b : np.ndarray
        Second matrix with shape (n, p) or (p, n) if transpose_b is True
    transpose_b : bool, optional
        Whether to transpose matrix b before multiplication. Default is False.

    Returns
    -------
    np.ndarray
        Result of matrix multiplication with shape (m, p)

    Raises
    ------
    ValueError
        If matrix dimensions are incompatible for multiplication
    TypeError
        If inputs are not NumPy arrays

    Examples
    --------
    Basic matrix multiplication:

    >>> a = np.array([[1, 2], [3, 4]])
    >>> b = np.array([[5, 6], [7, 8]])
    >>> result = matrix_multiply(a, b)
    >>> result.shape
    (2, 2)

    With transpose:

    >>> b_T = np.array([[5, 7], [6, 8]])
    >>> result = matrix_multiply(a, b_T, transpose_b=True)

    Notes
    -----
    This function uses NumPy's optimized BLAS routines for efficiency.
    For sparse matrices, consider using scipy.sparse instead.

    Warnings
    --------
    Large matrix multiplications can consume significant memory.
    Monitor memory usage for matrices larger than 10000x10000.
    """
    if transpose_b:
        b = b.T
    return np.dot(a, b)


class DataProcessor:
    """
    A class for processing data with NumPy-style docstrings.

    This class demonstrates various NumPy-style documentation patterns
    including class-level, method, and property documentation.

    Parameters
    ----------
    data : List[str]
        Initial data to process
    config : dict, optional
        Optional configuration dictionary

    Attributes
    ----------
    data : List[str]
        The data being processed
    config : dict
        Configuration settings
    item_count : int
        Number of items in the dataset (read-only property)

    Raises
    ------
    ValueError
        If data is empty

    Examples
    --------
    >>> processor = DataProcessor(["item1", "item2", "item3"])
    >>> processor.item_count
    3
    """

    def __init__(self, data: List[str], config: Optional[dict] = None):
        if not data:
            raise ValueError("Data cannot be empty")
        self.data = data
        self.config = config or {}

    def process(self, filters: List[str] = None) -> List[str]:
        """
        Process the data with optional filters.

        Parameters
        ----------
        filters : List[str], optional
            List of filter expressions to apply. If None, no filtering
            is performed.

        Returns
        -------
        List[str]
            Processed data results after applying filters

        Raises
        ------
        RuntimeError
            If processing fails due to invalid filter expressions
        """
        if filters:
            return [item for item in self.data if any(f in item for f in filters)]
        return self.data

    @property
    def item_count(self) -> int:
        """
        Get the number of items in the dataset.

        Returns
        -------
        int
            Number of items currently stored
        """
        return len(self.data)

    @staticmethod
    def validate_input(value: str) -> bool:
        """
        Validate input string.

        Parameters
        ----------
        value : str
            String to validate

        Returns
        -------
        bool
            True if valid, False otherwise
        """
        return isinstance(value, str) and len(value) > 0


def complex_function(
    x: np.ndarray,
    y: np.ndarray,
    weights: Optional[np.ndarray] = None,
    normalize: bool = True,
) -> Tuple[np.ndarray, dict]:
    """
    Perform complex array operations with multiple return values.

    This function demonstrates NumPy-style documentation for functions
    with complex parameter types and multiple return values.

    Parameters
    ----------
    x : np.ndarray
        First input array of shape (n, m)
    y : np.ndarray
        Second input array of shape (n, m)
    weights : np.ndarray, optional
        Weight array of shape (n,). If not provided, uniform weights
        are used.
    normalize : bool, optional
        Whether to normalize the output. Default is True.

    Returns
    -------
    result : np.ndarray
        Computed result array of shape (n, m)
    metadata : dict
        Dictionary containing computation metadata:
        - 'mean': Mean of result
        - 'std': Standard deviation of result
        - 'normalized': Whether result was normalized

    Raises
    ------
    ValueError
        If x and y have incompatible shapes
    TypeError
        If inputs are not NumPy arrays

    See Also
    --------
    numpy.multiply : Element-wise multiplication
    numpy.average : Compute weighted average

    Notes
    -----
    This function uses vectorized operations for efficiency.
    Time complexity is O(n*m).

    Examples
    --------
    >>> x = np.array([[1, 2], [3, 4]])
    >>> y = np.array([[5, 6], [7, 8]])
    >>> result, metadata = complex_function(x, y)
    >>> result.shape
    (2, 2)
    """
    result = x * y
    if weights is not None:
        result = result * weights[:, np.newaxis]
    if normalize:
        result = result / np.max(result)

    metadata = {
        "mean": np.mean(result),
        "std": np.std(result),
        "normalized": normalize,
    }

    return result, metadata
