"""
Streaming I/O Utilities
---------------------
Utilities for streaming file I/O to reduce memory usage.

This module provides tools for efficiently reading and processing large files and repositories.
"""

import glob
import logging
import mmap
import os
from contextlib import contextmanager
from typing import Any, Generator, Iterator, List, Tuple

logger = logging.getLogger(__name__)


class ObjectPool:
    """
    Simple object pool to reuse objects and reduce memory allocations.
    """

    def __init__(self, factory, max_size=100) -> None:
        """
        Initialize the object pool.

        Args:
            factory: A function that creates new objects
            max_size: Maximum size of the pool
        """
        self.factory = factory
        self.max_size = max_size
        self.pool = []

    def get(self) -> Any:
        """Get an object from the pool or create a new one."""
        if self.pool:
            return self.pool.pop()
        return self.factory()

    def release(self, obj) -> None:
        """Release an object back to the pool."""
        if len(self.pool) < self.max_size:
            self.pool.append(obj)


@contextmanager
def mmap_io(file_path: str, mode: str = "r") -> Iterator[mmap.mmap]:
    """
    Memory-mapped file I/O context manager.
    Provides efficient, stream-like access to large files.

    Args:
        file_path: Path to the file
        mode: File mode ('r' for read-only, 'r+' for read-write)

    Yields:
        Memory-mapped file object
    """
    try:
        mode_flag = os.O_RDONLY if mode == "r" else os.O_RDWR
        fd = os.open(file_path, mode_flag)
        file_size = os.path.getsize(file_path)

        if file_size == 0:
            # Can't mmap empty files, fall back to regular I/O
            os.close(fd)
            with open(file_path, mode) as f:
                yield f.read()
            return

        access = mmap.ACCESS_READ if mode == "r" else mmap.ACCESS_WRITE
        mapped = mmap.mmap(fd, 0, access=access)

        try:
            yield mapped
        finally:
            mapped.close()
            os.close(fd)
    except (IOError, ValueError) as e:
        logger.warning(
            f"Could not memory-map {file_path}: {str(e)}. Falling back to standard I/O."
        )
        # Fall back to regular I/O
        with open(file_path, mode) as f:
            yield f.read()


def read_file_chunks(
    file_path: str, chunk_size: int = 1024 * 1024
) -> Generator[str, None, None]:
    """
    Read a file in chunks to reduce memory usage.

    Args:
        file_path: Path to the file
        chunk_size: Size of each chunk in bytes

    Yields:
        File content chunks
    """
    with open(file_path, "r", encoding="utf-8") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            yield chunk


def stream_process_file(file_path: str, processor_func, **kwargs) -> Any:
    """
    Process a file in a streaming fashion.

    Args:
        file_path: Path to the file
        processor_func: Function to process the file content
        **kwargs: Additional arguments to pass to the processor

    Returns:
        Result of processing
    """
    # For small files, read the whole thing
    file_size = os.path.getsize(file_path)

    if file_size < 10 * 1024 * 1024:  # Less than 10MB
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            return processor_func(content, **kwargs)

    # For large files, use memory mapping
    try:
        with mmap_io(file_path) as mm:
            # Convert to string for processing
            content = mm.read().decode("utf-8")
            return processor_func(content, **kwargs)
    except (UnicodeDecodeError, OSError, MemoryError, IOError) as e:
        # Specific exceptions from mmap and file processing:
        # - UnicodeDecodeError: File encoding issues (binary files, wrong encoding)
        # - OSError: OS-level errors (permissions, file descriptors, unsupported operations)
        # - MemoryError: System memory limitations for large files
        # - IOError: General I/O errors during file access
        # Fallback to chunk processing ensures files can still be analyzed.
        logger.warning(
            f"Error processing {file_path} with mmap: {str(e)}. Falling back to chunk processing.",
            exc_info=True
        )
        # Fallback to chunk processing
        chunks = []
        for chunk in read_file_chunks(file_path):
            chunks.append(chunk)
        return processor_func("".join(chunks), **kwargs)
    except (ValueError, TypeError, AttributeError, RuntimeError) as e:
        # Specific exceptions from processor_func execution:
        # - ValueError: Invalid input data or calculations in processor
        # - TypeError: Type mismatches during processing
        # - AttributeError: Missing attributes on processed objects
        # - RuntimeError: General runtime errors in processor logic
        # Fallback to chunk processing with different memory layout may succeed.
        logger.warning(
            f"Error in processor_func for {file_path} with mmap: {str(e)}. Falling back to chunk processing.",
            exc_info=True
        )
        # Fallback to chunk processing
        chunks = []
        for chunk in read_file_chunks(file_path):
            chunks.append(chunk)
        return processor_func("".join(chunks), **kwargs)


def chunked_file_list(
    directory: str, patterns: List[str], chunk_size: int = 100
) -> Generator[List[str], None, None]:
    """
    Get a list of files in a directory matching patterns, yielded in chunks.

    Args:
        directory: Directory to search
        patterns: List of glob patterns to match
        chunk_size: Number of files per chunk

    Yields:
        Lists of file paths
    """
    all_files = []
    for pattern in patterns:
        all_files.extend(glob.glob(os.path.join(directory, pattern), recursive=True))

    # Yield in chunks
    for i in range(0, len(all_files), chunk_size):
        yield all_files[i : i + chunk_size]


def estimate_repository_size(directory: str) -> Tuple[int, int]:
    """
    Estimate the size of a code repository.

    Args:
        directory: Root directory of the repository

    Returns:
        Tuple of (file_count, total_size_bytes)
    """
    file_count = 0
    total_size = 0

    for root, _, files in os.walk(directory):
        for file in files:
            # Skip hidden files and directories
            if file.startswith("."):
                continue

            # Skip common binary and non-code files
            if file.endswith((".jpg", ".png", ".gif", ".pdf", ".zip", ".tar", ".gz")):
                continue

            file_path = os.path.join(root, file)
            try:
                total_size += os.path.getsize(file_path)
                file_count += 1
            except (IOError, OSError):
                pass

    return file_count, total_size
