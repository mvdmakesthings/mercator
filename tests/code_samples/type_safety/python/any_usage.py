"""Python code using Any type for type evasion.

This module demonstrates the use of typing.Any, which technically
satisfies type annotation requirements but bypasses type checking.
Code using Any should be considered as having reduced type safety
compared to explicit concrete types.

Type Safety Metrics:
- Functions with type hints: 4/4 (100%)
- Parameters with type hints: 6/6 (100%)
- Return type hints: 4/4 (100%)
- Functions using Any: 3/4 (75%)
- Effective type safety: ~40% (Any counts as type hint but is unsafe)
"""

from typing import Any, List, Dict, Optional, Tuple


def process_any(data: Any) -> Any:
    """Process arbitrary data with Any type.

    This function uses Any for both input and output, which means
    type safety is completely bypassed. The type checker cannot
    provide any assistance.

    Args:
        data: Arbitrary data (Any type - no type safety)

    Returns:
        Arbitrary result (Any type - no type safety)
    """
    return data


def mixed_any(x: int, y: Any) -> List[Any]:
    """Mix typed and Any parameters.

    This function has one properly typed parameter (x: int) and
    one unsafe parameter (y: Any). The return type is also Any-based.

    Args:
        x: Integer value (properly typed)
        y: Arbitrary value (Any - no type safety)

    Returns:
        List containing both values (Any elements - reduced safety)
    """
    return [x, y]


def flexible_processor(input_value: Any, options: Dict[str, Any]) -> Optional[Any]:
    """Process with flexible typing.

    This function accepts Any input and a dictionary with Any values.
    While the structure is typed (Dict), the contents are not.

    Args:
        input_value: Input data (Any - no type safety)
        options: Configuration with Any values (partially typed)

    Returns:
        Result or None (Any - no type safety)
    """
    if input_value is None:
        return None
    return input_value


def tuple_any(items: Tuple[Any, ...]) -> Any:
    """Process tuple with Any elements.

    This function accepts a tuple but with no type safety for elements.

    Args:
        items: Variable-length tuple of Any (no element type safety)

    Returns:
        Some result (Any - no type safety)
    """
    return items[0] if items else None


class FlexibleHandler:
    """Class using Any for flexibility over type safety."""

    def handle(self, data: Any) -> Any:
        """Handle arbitrary data.

        Args:
            data: Any type data

        Returns:
            Any type result
        """
        return data

    def transform(self, input_data: Any, config: Dict[str, Any]) -> List[Any]:
        """Transform data with configuration.

        Args:
            input_data: Input of any type
            config: Configuration dictionary with Any values

        Returns:
            List of transformed items (Any elements)
        """
        return [input_data]

    def batch_process(self, items: List[Any]) -> Dict[str, Any]:
        """Process batch of items.

        Args:
            items: List with Any elements

        Returns:
            Dictionary with string keys and Any values
        """
        return {"count": len(items), "items": items}
