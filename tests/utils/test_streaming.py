"""
Unit tests for code_analysis/utils/streaming.py

Tests cover ObjectPool, mmap_io, read_file_chunks, stream_process_file,
and estimate_repository_size to achieve 90%+ coverage.
"""

import os
import mmap
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open

from code_analysis.utils.streaming import (
    ObjectPool,
    mmap_io,
    read_file_chunks,
    stream_process_file,
    estimate_repository_size,
)


class TestObjectPool:
    """Test ObjectPool class for object reuse."""

    def test_object_pool_initialization(self):
        """Test ObjectPool initialization with factory and max_size."""
        factory = lambda: {"data": []}
        pool = ObjectPool(factory, max_size=5)

        assert pool.max_size == 5
        assert len(pool.pool) == 0
        assert pool.factory == factory

    def test_object_pool_get_from_empty_pool(self):
        """Test getting object from empty pool creates new instance."""
        factory = lambda: {"count": 0}
        pool = ObjectPool(factory, max_size=3)

        obj = pool.get()

        assert obj == {"count": 0}
        assert len(pool.pool) == 0  # Pool still empty after get

    def test_object_pool_get_from_populated_pool(self):
        """Test getting object from populated pool reuses existing object."""
        pool = ObjectPool(lambda: {"new": True}, max_size=3)
        pool.pool.append({"reused": True})

        obj = pool.get()

        assert obj == {"reused": True}
        assert len(pool.pool) == 0  # Object removed from pool

    def test_object_pool_release_under_max_size(self):
        """Test releasing object to pool when under max_size."""
        pool = ObjectPool(lambda: {}, max_size=2)

        pool.release({"obj": 1})

        assert len(pool.pool) == 1
        assert {"obj": 1} in pool.pool

    def test_object_pool_release_at_max_size(self):
        """Test releasing object to full pool discards it."""
        pool = ObjectPool(lambda: {}, max_size=2)
        pool.pool = [{"obj": 1}, {"obj": 2}]

        pool.release({"obj": 3})  # Should be discarded

        assert len(pool.pool) == 2
        assert {"obj": 3} not in pool.pool


class TestMmapIO:
    """Test mmap_io context manager for memory-mapped file I/O."""

    def test_mmap_io_read_normal_file(self, tmp_path):
        """Test mmap_io with normal file returns memory-mapped object."""
        file = tmp_path / "test.txt"
        file.write_text("Hello World")

        with mmap_io(str(file), "r") as mm:
            content = mm.read().decode("utf-8")
            assert content == "Hello World"
            assert isinstance(mm, mmap.mmap)

    def test_mmap_io_empty_file(self, tmp_path):
        """Test mmap_io with empty file falls back to regular I/O."""
        file = tmp_path / "empty.txt"
        file.write_text("")

        with mmap_io(str(file), "r") as content:
            # Empty file fallback returns string, not mmap
            assert content == ""
            assert isinstance(content, str)

    def test_mmap_io_write_mode(self, tmp_path):
        """Test mmap_io supports write mode."""
        file = tmp_path / "write.txt"
        file.write_text("Initial content")

        with mmap_io(str(file), "r+") as mm:
            assert isinstance(mm, mmap.mmap)
            # Can read and write
            content = mm.read()
            assert b"Initial" in content

    def test_mmap_io_permission_error(self, tmp_path):
        """Test mmap_io falls back to regular I/O on permission errors."""
        file = tmp_path / "readonly.txt"
        file.write_text("data")

        # Mock os.open to raise PermissionError
        with patch('os.open', side_effect=PermissionError("Access denied")):
            with patch('builtins.open', mock_open(read_data="data")):
                with mmap_io(str(file), "r") as content:
                    # Should fallback to regular I/O
                    assert content == "data"

    def test_mmap_io_nonexistent_file(self):
        """Test mmap_io raises FileNotFoundError for missing files."""
        with pytest.raises(FileNotFoundError):
            with mmap_io("/nonexistent/file.txt", "r") as mm:
                pass

    def test_mmap_io_cleanup(self, tmp_path):
        """Test mmap_io properly closes mmap and file descriptor."""
        file = tmp_path / "cleanup.txt"
        file.write_text("content")

        mm_ref = None
        with mmap_io(str(file), "r") as mm:
            mm_ref = mm
            assert not mm.closed

        # After context exit, mmap should be closed
        assert mm_ref.closed


class TestReadFileChunks:
    """Test read_file_chunks generator for chunked file reading."""

    def test_read_file_chunks_small_file(self, tmp_path):
        """Test read_file_chunks with file smaller than chunk_size."""
        file = tmp_path / "small.txt"
        file.write_text("Hello World")

        chunks = list(read_file_chunks(str(file), chunk_size=5))

        assert chunks == ["Hello", " Worl", "d"]

    def test_read_file_chunks_exact_chunk_size(self, tmp_path):
        """Test read_file_chunks when file size equals chunk_size."""
        file = tmp_path / "exact.txt"
        file.write_text("12345")

        chunks = list(read_file_chunks(str(file), chunk_size=5))

        assert chunks == ["12345"]
        assert len(chunks) == 1

    def test_read_file_chunks_empty_file(self, tmp_path):
        """Test read_file_chunks with empty file returns no chunks."""
        file = tmp_path / "empty.txt"
        file.write_text("")

        chunks = list(read_file_chunks(str(file)))

        assert chunks == []

    def test_read_file_chunks_large_chunk_size(self, tmp_path):
        """Test read_file_chunks with chunk_size larger than file."""
        file = tmp_path / "data.txt"
        file.write_text("Short content")

        chunks = list(read_file_chunks(str(file), chunk_size=1024*1024))

        assert len(chunks) == 1
        assert chunks[0] == "Short content"


class TestStreamProcessFile:
    """Test stream_process_file for processing files with optimal strategy."""

    def test_stream_process_file_small_file(self, tmp_path):
        """Test stream_process_file uses direct read for small files (<10MB)."""
        file = tmp_path / "small.py"
        file.write_text("def foo(): pass")

        def processor(content):
            return len(content)

        result = stream_process_file(str(file), processor)

        assert result == 15

    def test_stream_process_file_unicode_error(self, tmp_path):
        """Test stream_process_file handles UnicodeDecodeError with fallback."""
        file = tmp_path / "binary.dat"
        file.write_bytes(b'\x80\x81\x82\x83')  # Invalid UTF-8

        def processor(content):
            return "processed"

        # Mock mmap_io to raise UnicodeDecodeError
        with patch('code_analysis.utils.streaming.mmap_io') as mock_mmap:
            mock_mm = MagicMock()
            mock_mm.read.side_effect = UnicodeDecodeError('utf-8', b'', 0, 1, 'invalid')
            mock_mmap.return_value.__enter__.return_value = mock_mm

            # Should fallback to chunk processing, which will also fail with same error
            with pytest.raises(UnicodeDecodeError):
                stream_process_file(str(file), processor)

    def test_stream_process_file_memory_error(self, tmp_path):
        """Test stream_process_file falls back to chunked processing on MemoryError."""
        file = tmp_path / "large.py"
        file.write_text("# " * 100)

        def processor(content):
            return len(content)

        # Mock mmap_io to raise MemoryError
        with patch('code_analysis.utils.streaming.mmap_io', side_effect=MemoryError("Out of memory")):
            result = stream_process_file(str(file), processor)

            # Should fallback to chunk processing successfully
            assert isinstance(result, int)
            assert result > 0

    def test_stream_process_file_unexpected_exception(self, tmp_path):
        """Test stream_process_file handles unexpected exceptions gracefully."""
        file = tmp_path / "test.py"
        file.write_text("content")

        def processor(content):
            return content.upper()

        # Mock mmap_io to raise unexpected exception
        with patch('code_analysis.utils.streaming.mmap_io', side_effect=RuntimeError("Unexpected error")):
            result = stream_process_file(str(file), processor)

            # Should fallback to chunk processing
            assert result == "CONTENT"

    def test_stream_process_file_with_kwargs(self, tmp_path):
        """Test stream_process_file forwards kwargs to processor function."""
        file = tmp_path / "data.txt"
        file.write_text("test data")

        def processor(content, prefix="", suffix=""):
            return f"{prefix}{content}{suffix}"

        result = stream_process_file(str(file), processor, prefix="[", suffix="]")

        assert result == "[test data]"


class TestEstimateRepositorySize:
    """Test estimate_repository_size for calculating repository metrics."""

    def test_estimate_repository_size_basic(self, tmp_path):
        """Test estimate_repository_size counts files and calculates size."""
        (tmp_path / "file1.py").write_text("x" * 100)
        (tmp_path / "file2.py").write_text("y" * 200)

        count, size = estimate_repository_size(str(tmp_path))

        assert count == 2
        assert size == 300

    def test_estimate_repository_size_skip_hidden(self, tmp_path):
        """Test estimate_repository_size skips hidden files (dotfiles)."""
        (tmp_path / "visible.py").write_text("x" * 100)
        (tmp_path / ".hidden.py").write_text("y" * 100)
        # Note: Files inside hidden dirs (.git/config) are NOT skipped,
        # only files that start with "." themselves are skipped
        (tmp_path / ".git").mkdir()
        (tmp_path / ".git" / "config").write_text("z" * 100)

        count, size = estimate_repository_size(str(tmp_path))

        # Should count visible.py and .git/config (config doesn't start with .)
        # but NOT .hidden.py (starts with .)
        assert count == 2
        assert size == 200

    def test_estimate_repository_size_skip_binary(self, tmp_path):
        """Test estimate_repository_size skips binary file extensions."""
        (tmp_path / "code.py").write_text("x" * 100)
        (tmp_path / "image.jpg").write_bytes(b"binary" * 100)
        (tmp_path / "archive.zip").write_bytes(b"data" * 100)
        (tmp_path / "document.pdf").write_bytes(b"pdf" * 100)
        (tmp_path / "photo.png").write_bytes(b"png" * 100)
        (tmp_path / "icon.gif").write_bytes(b"gif" * 100)

        count, size = estimate_repository_size(str(tmp_path))

        # Should only count code.py
        assert count == 1
        assert size == 100

    def test_estimate_repository_size_io_error(self, tmp_path):
        """Test estimate_repository_size handles I/O errors gracefully."""
        (tmp_path / "good.py").write_text("x" * 100)
        (tmp_path / "bad.py").write_text("y" * 200)

        # Mock os.getsize to raise IOError for bad.py
        original_getsize = os.path.getsize

        def mock_getsize(path):
            if "bad.py" in path:
                raise IOError("Permission denied")
            return original_getsize(path)

        with patch('os.path.getsize', side_effect=mock_getsize):
            count, size = estimate_repository_size(str(tmp_path))

            # Should only count good.py, skip bad.py due to IOError
            assert count == 1
            assert size == 100

    def test_estimate_repository_size_nested_dirs(self, tmp_path):
        """Test estimate_repository_size recursively processes nested directories."""
        (tmp_path / "dir1").mkdir()
        (tmp_path / "dir1" / "file1.py").write_text("x" * 100)
        (tmp_path / "dir2").mkdir()
        (tmp_path / "dir2" / "file2.py").write_text("y" * 200)
        (tmp_path / "dir2" / "subdir").mkdir()
        (tmp_path / "dir2" / "subdir" / "file3.py").write_text("z" * 300)

        count, size = estimate_repository_size(str(tmp_path))

        assert count == 3
        assert size == 600
