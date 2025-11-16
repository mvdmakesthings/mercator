"""
Test fixture for async function detection.

Contains various async function patterns to validate detection.
"""
import asyncio
from typing import List


# Simple async function
async def fetch_data():
    """Fetch data asynchronously."""
    await asyncio.sleep(1)
    return {"data": "value"}


# Async function with parameters
async def fetch_user(user_id: int) -> dict:
    """Fetch user by ID."""
    await asyncio.sleep(0.5)
    return {"id": user_id, "name": "John Doe"}


# Async function with multiple awaits
async def process_batch(items: List[str]):
    """Process multiple items concurrently."""
    results = []
    for item in items:
        result = await fetch_data()
        results.append(result)
    return results


# Async generator
async def async_generator():
    """Generate values asynchronously."""
    for i in range(10):
        await asyncio.sleep(0.1)
        yield i


# Async context manager
async def async_with_example():
    """Use async context manager."""
    async with some_async_context():
        await do_something()


# Regular (non-async) function for contrast
def regular_function():
    """Regular synchronous function."""
    return "not async"


# Total async functions: 5
# Total regular functions: 1
