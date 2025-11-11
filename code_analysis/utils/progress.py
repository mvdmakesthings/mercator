"""Progress reporting utilities for code analysis."""
import abc
import logging
from typing import Callable, Optional


class ProgressReporter(abc.ABC):
    """Abstract base class for progress reporting."""

    @abc.abstractmethod
    def update(self, current: int, total: int) -> None:
        """Update progress status.

        Args:
            current: Current number of processed items
            total: Total number of items to process
        """
        pass


class CallbackProgressReporter(ProgressReporter):
    """Progress reporter that uses a callback function."""

    def __init__(self, callback: Callable[[int, int], None]):
        """Initialize with callback function.

        Args:
            callback: Function to call with progress updates
        """
        self.callback = callback

    def update(self, current: int, total: int) -> None:
        """Update progress via callback.

        Args:
            current: Current number of processed items
            total: Total number of items to process
        """
        try:
            self.callback(current, total)
        except Exception as e:
            # Catching broad Exception here is intentional:
            # User-provided callbacks can fail in unpredictable ways.
            # Progress failures shouldn't crash analysis.
            logging.warning("Progress callback failed: %s", e, exc_info=True)


def create_progress_reporter(
    callback: Optional[Callable[[int, int], None]] = None
) -> Optional[ProgressReporter]:
    """Create a progress reporter from a callback function.

    Args:
        callback: Optional callback function for progress updates

    Returns:
        ProgressReporter instance or None if no callback provided
    """
    if callback:
        return CallbackProgressReporter(callback)
    return None