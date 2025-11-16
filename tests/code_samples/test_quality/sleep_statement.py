"""
Sleep Statement in Tests Example - Python
This file demonstrates test smell: using sleep/delays in tests.
Sleep statements make tests slow, flaky, and unreliable.
Proper mocking or async testing should be used instead.
"""

import time
import pytest
from typing import List, Dict
from datetime import datetime


class AsyncService:
    """Simulates an async service for testing."""

    def __init__(self):
        self.data: List[str] = []
        self.processing = False

    def start_processing(self) -> None:
        self.processing = True
        # Simulates async operation

    def get_status(self) -> str:
        return "processing" if self.processing else "idle"

    def complete_processing(self) -> None:
        self.processing = False


def test_async_service_with_sleep():
    """Test async service - SMELL: Uses time.sleep()."""
    service = AsyncService()
    service.start_processing()

    # SMELL: Sleep makes test slow and potentially flaky
    time.sleep(2)  # Wait for processing to "complete"

    assert service.get_status() == "processing"


def test_delayed_initialization():
    """Test delayed initialization - SMELL: Uses time.sleep()."""
    service = AsyncService()

    # SMELL: Arbitrary sleep delay
    time.sleep(1)  # Wait for "initialization"

    assert service.data == []
    assert not service.processing


def test_multiple_sleeps_in_sequence():
    """Test sequence of operations - SMELL: Multiple sleep calls."""
    service = AsyncService()

    # SMELL: Multiple sleeps make test very slow
    time.sleep(0.5)
    service.start_processing()

    time.sleep(1.0)
    status = service.get_status()

    time.sleep(0.5)
    assert status == "processing"


class TestWithSleepStatements:
    """Test suite with various sleep-related smells."""

    def test_polling_with_sleep(self):
        """Test polling mechanism - SMELL: Sleep in loop."""
        service = AsyncService()
        service.start_processing()

        # SMELL: Polling with sleep is slow and unreliable
        max_retries = 5
        for i in range(max_retries):
            time.sleep(0.5)
            if service.get_status() == "idle":
                break

        # Test might pass or fail depending on timing
        assert service.get_status() in ["processing", "idle"]

    def test_rate_limiting_simulation(self):
        """Test rate limiting - SMELL: Sleep for timing."""
        service = AsyncService()
        start_time = datetime.now()

        # SMELL: Using sleep to test timing behavior
        time.sleep(2)
        service.start_processing()

        elapsed = (datetime.now() - start_time).total_seconds()
        assert elapsed >= 2

    def test_timeout_behavior(self):
        """Test timeout - SMELL: Sleep to simulate timeout."""
        service = AsyncService()
        service.start_processing()

        # SMELL: Long sleep to test timeout
        time.sleep(3)

        # This test takes 3 seconds every time it runs
        assert True

    def test_batch_processing_with_delays(self):
        """Test batch processing - SMELL: Sleep between operations."""
        service = AsyncService()
        items = ["item1", "item2", "item3"]

        # SMELL: Sleep between each operation
        for item in items:
            service.data.append(item)
            time.sleep(0.5)  # Wait between items

        assert len(service.data) == 3

    def test_conditional_sleep(self):
        """Test with conditional sleep - SMELL: Sleep in if statement."""
        service = AsyncService()

        # SMELL: Conditional sleep based on state
        if not service.processing:
            time.sleep(1)  # Wait before starting

        service.start_processing()
        assert service.get_status() == "processing"

    def test_sleep_for_database_commit(self):
        """Test database commit - SMELL: Sleep for persistence."""
        data: Dict[str, str] = {}

        # SMELL: Sleeping to wait for "database commit"
        data["key"] = "value"
        time.sleep(1.5)  # Wait for commit

        assert "key" in data
        assert data["key"] == "value"
