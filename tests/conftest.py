"""
Pytest configuration and fixtures for the test suite.

This module provides shared fixtures and setup/teardown logic for all tests.
"""
import pytest

from code_analysis.metrics import MetricsRegistry
from code_analysis.metrics.registration import register_default_extractors, reset_registration_state


@pytest.fixture(scope="session", autouse=True)
def setup_metrics_extractors():
    """
    Fixture to register default metrics extractors once per test session.

    This fixture runs automatically for all tests (autouse=True) and ensures
    that metric extractors are registered before any tests execute.

    The session scope means this runs once at the beginning of the test session,
    not once per test.
    """
    # Register extractors for the test session
    register_default_extractors(force=True)
    yield
    # No cleanup needed - registry state is managed per-session


@pytest.fixture(scope="function")
def clean_metrics_registry():
    """
    Fixture to provide a clean metrics registry for tests that need isolation.

    Usage:
        def test_something(clean_metrics_registry):
            # Registry is cleared before this test
            # Register only specific extractors needed for test
            MetricsRegistry.register(LocExtractor())
            # Test code here...

    This fixture should be explicitly requested by tests that need a clean slate,
    rather than the default session-level registration.
    """
    # Clear registry before test
    MetricsRegistry.clear()
    reset_registration_state()
    yield
    # Re-register default extractors for other tests
    register_default_extractors(force=True)
