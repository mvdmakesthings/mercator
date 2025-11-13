"""
Tests for security validation utilities.

This module tests path traversal prevention, file size enforcement,
and other security validation functions.
"""

import os
import tempfile
from pathlib import Path

import pytest

from code_analysis.utils.validation import (
    FileSizeError,
    PathSecurityError,
    enforce_file_size_limit,
    validate_file_for_analysis,
    validate_path_security,
)


class TestPathSecurityValidation:
    """Tests for path security validation against traversal attacks."""

    def test_validate_simple_path(self, tmp_path):
        """Test validating a simple, safe path."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        validated = validate_path_security(test_file)
        assert validated.is_absolute()
        assert validated.exists()

    def test_validate_relative_path(self, tmp_path):
        """Test that relative paths are resolved to absolute."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        # Change to tmp directory and use relative path
        original_cwd = Path.cwd()
        try:
            os.chdir(tmp_path)
            validated = validate_path_security(Path("test.txt"))
            assert validated.is_absolute()
            assert validated == test_file
        finally:
            os.chdir(original_cwd)

    def test_reject_null_bytes_in_path(self):
        """Test that paths with null bytes are rejected."""
        malicious_path = Path("file\x00.txt")

        with pytest.raises(PathSecurityError, match="null bytes"):
            validate_path_security(malicious_path)

    def test_path_traversal_detection_with_base(self, tmp_path):
        """Test detection of path traversal attacks when base is specified."""
        # Create a base directory
        base_dir = tmp_path / "allowed"
        base_dir.mkdir()

        # Create a file outside the base
        outside_file = tmp_path / "outside.txt"
        outside_file.write_text("content")

        # Try to access file outside base using relative path
        with pytest.raises(PathSecurityError, match="Path traversal detected"):
            validate_path_security(Path("../outside.txt"), allowed_base=base_dir)

    def test_path_traversal_absolute_path_outside_base(self, tmp_path):
        """Test that absolute paths outside base are rejected."""
        base_dir = tmp_path / "allowed"
        base_dir.mkdir()

        outside_dir = tmp_path / "forbidden"
        outside_dir.mkdir()
        outside_file = outside_dir / "secret.txt"
        outside_file.write_text("secret")

        with pytest.raises(PathSecurityError, match="Path traversal detected"):
            validate_path_security(outside_file, allowed_base=base_dir)

    def test_allow_path_within_base(self, tmp_path):
        """Test that paths within base directory are allowed."""
        base_dir = tmp_path / "allowed"
        base_dir.mkdir()

        sub_dir = base_dir / "subdir"
        sub_dir.mkdir()

        test_file = sub_dir / "test.txt"
        test_file.write_text("content")

        validated = validate_path_security(test_file, allowed_base=base_dir)
        assert validated == test_file

    def test_symlink_resolution(self, tmp_path):
        """Test that symlinks are resolved and validated."""
        # Create a real file
        real_file = tmp_path / "real.txt"
        real_file.write_text("content")

        # Create a symlink to it
        symlink = tmp_path / "link.txt"
        symlink.symlink_to(real_file)

        # Validate symlink - should resolve to real file
        validated = validate_path_security(symlink)
        assert validated == real_file.resolve()

    def test_symlink_outside_base_rejected(self, tmp_path):
        """Test that symlinks pointing outside base are rejected."""
        base_dir = tmp_path / "allowed"
        base_dir.mkdir()

        # Create file outside base
        outside_file = tmp_path / "outside.txt"
        outside_file.write_text("secret")

        # Create symlink inside base pointing outside
        symlink = base_dir / "link.txt"
        symlink.symlink_to(outside_file)

        # Should be rejected because it resolves outside base
        with pytest.raises(PathSecurityError, match="Path traversal detected"):
            validate_path_security(symlink, allowed_base=base_dir)

    def test_dot_dot_components_resolved(self, tmp_path):
        """Test that .. components are properly resolved."""
        base_dir = tmp_path / "base"
        base_dir.mkdir()

        sub1 = base_dir / "sub1"
        sub1.mkdir()
        sub2 = base_dir / "sub2"
        sub2.mkdir()

        test_file = sub2 / "test.txt"
        test_file.write_text("content")

        # Path with .. that stays within base
        tricky_path = sub1 / ".." / "sub2" / "test.txt"
        validated = validate_path_security(tricky_path, allowed_base=base_dir)
        assert validated == test_file

    def test_base_directory_itself_allowed(self, tmp_path):
        """Test that the base directory itself can be validated."""
        base_dir = tmp_path / "base"
        base_dir.mkdir()

        validated = validate_path_security(base_dir, allowed_base=base_dir)
        assert validated == base_dir

    def test_nonexistent_path_without_base(self, tmp_path):
        """Test that nonexistent paths are allowed when no base is specified."""
        nonexistent = tmp_path / "doesnt_exist.txt"

        # Should not raise when no base specified
        validated = validate_path_security(nonexistent)
        assert validated.is_absolute()

    def test_nonexistent_path_with_base_rejected(self, tmp_path):
        """Test that nonexistent paths are rejected when base is specified."""
        base_dir = tmp_path / "base"
        base_dir.mkdir()

        nonexistent = base_dir / "doesnt_exist.txt"

        with pytest.raises(FileNotFoundError):
            validate_path_security(nonexistent, allowed_base=base_dir)

    def test_invalid_path_type_rejected(self):
        """Test that non-path types are rejected."""
        with pytest.raises(TypeError, match="Path must be a string or Path object"):
            validate_path_security(123)

        with pytest.raises(TypeError, match="Path must be a string or Path object"):
            validate_path_security(None)

    def test_string_path_accepted(self, tmp_path):
        """Test that string paths are accepted and converted."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        validated = validate_path_security(str(test_file))
        assert isinstance(validated, Path)
        assert validated == test_file


class TestFileSizeEnforcement:
    """Tests for file size limit enforcement."""

    def test_small_file_allowed(self, tmp_path):
        """Test that small files pass validation."""
        test_file = tmp_path / "small.txt"
        test_file.write_text("Hello, World!")

        file_size = enforce_file_size_limit(test_file)
        assert file_size == 13  # len("Hello, World!")

    def test_empty_file_allowed(self, tmp_path):
        """Test that empty files are allowed."""
        test_file = tmp_path / "empty.txt"
        test_file.write_text("")

        file_size = enforce_file_size_limit(test_file)
        assert file_size == 0

    def test_file_at_limit_allowed(self, tmp_path):
        """Test that file exactly at size limit is allowed."""
        test_file = tmp_path / "at_limit.txt"
        limit = 1024  # 1KB

        # Create file exactly at limit
        test_file.write_bytes(b"x" * limit)

        file_size = enforce_file_size_limit(test_file, max_size=limit)
        assert file_size == limit

    def test_file_one_byte_over_rejected(self, tmp_path):
        """Test that file one byte over limit is rejected."""
        test_file = tmp_path / "over_limit.txt"
        limit = 1024  # 1KB

        # Create file one byte over limit
        test_file.write_bytes(b"x" * (limit + 1))

        with pytest.raises(FileSizeError, match="File too large"):
            enforce_file_size_limit(test_file, max_size=limit)

    def test_large_file_rejected(self, tmp_path):
        """Test that large files are rejected with clear error message."""
        test_file = tmp_path / "large.txt"
        max_size = 1024 * 1024  # 1MB

        # Create a 2MB file
        test_file.write_bytes(b"x" * (2 * 1024 * 1024))

        with pytest.raises(FileSizeError) as exc_info:
            enforce_file_size_limit(test_file, max_size=max_size)

        error_msg = str(exc_info.value)
        assert "2.00MB" in error_msg
        assert "1.00MB" in error_msg

    def test_default_100mb_limit(self, tmp_path):
        """Test that default limit is 100MB."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("small")

        # Should succeed with small file
        file_size = enforce_file_size_limit(test_file)
        assert file_size == 5

    def test_nonexistent_file_rejected(self, tmp_path):
        """Test that nonexistent files are rejected."""
        nonexistent = tmp_path / "doesnt_exist.txt"

        with pytest.raises(FileNotFoundError):
            enforce_file_size_limit(nonexistent)

    def test_directory_rejected(self, tmp_path):
        """Test that directories are rejected."""
        test_dir = tmp_path / "directory"
        test_dir.mkdir()

        with pytest.raises(FileSizeError, match="not a regular file"):
            enforce_file_size_limit(test_dir)

    def test_invalid_max_size_rejected(self, tmp_path):
        """Test that invalid max_size parameters are rejected."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        with pytest.raises(ValueError, match="max_size must be a positive integer"):
            enforce_file_size_limit(test_file, max_size=0)

        with pytest.raises(ValueError, match="max_size must be a positive integer"):
            enforce_file_size_limit(test_file, max_size=-100)

    def test_invalid_filepath_type_rejected(self):
        """Test that invalid filepath types are rejected."""
        with pytest.raises(TypeError, match="Filepath must be a string or Path object"):
            enforce_file_size_limit(123)

        with pytest.raises(TypeError, match="Filepath must be a string or Path object"):
            enforce_file_size_limit(None)

    def test_string_filepath_accepted(self, tmp_path):
        """Test that string filepaths are accepted."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        file_size = enforce_file_size_limit(str(test_file))
        assert file_size == 7


class TestValidateFileForAnalysis:
    """Tests for comprehensive file validation."""

    def test_valid_file_passes_all_checks(self, tmp_path):
        """Test that a valid file passes all validation checks."""
        test_file = tmp_path / "valid.txt"
        test_file.write_text("Valid content")

        validated_path, file_size = validate_file_for_analysis(test_file)

        assert validated_path == test_file
        assert file_size == 13

    def test_file_with_base_and_size_limit(self, tmp_path):
        """Test validation with both base directory and size limit."""
        base_dir = tmp_path / "base"
        base_dir.mkdir()

        test_file = base_dir / "test.txt"
        test_file.write_text("content")

        validated_path, file_size = validate_file_for_analysis(
            test_file,
            allowed_base=base_dir,
            max_size=1024,
        )

        assert validated_path == test_file
        assert file_size == 7

    def test_path_traversal_caught_in_combined_validation(self, tmp_path):
        """Test that path traversal is caught in combined validation."""
        base_dir = tmp_path / "base"
        base_dir.mkdir()

        outside_file = tmp_path / "outside.txt"
        outside_file.write_text("content")

        with pytest.raises(PathSecurityError):
            validate_file_for_analysis(outside_file, allowed_base=base_dir)

    def test_size_limit_caught_in_combined_validation(self, tmp_path):
        """Test that size limit is caught in combined validation."""
        test_file = tmp_path / "large.txt"
        test_file.write_bytes(b"x" * 2000)

        with pytest.raises(FileSizeError):
            validate_file_for_analysis(test_file, max_size=1000)

    def test_custom_size_limit(self, tmp_path):
        """Test custom size limit in combined validation."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("x" * 100)

        # Should pass with 1KB limit
        validated_path, file_size = validate_file_for_analysis(
            test_file, max_size=1024
        )
        assert file_size == 100

        # Should fail with 50 byte limit
        with pytest.raises(FileSizeError):
            validate_file_for_analysis(test_file, max_size=50)


class TestEdgeCases:
    """Tests for edge cases and corner conditions."""

    def test_unicode_filenames(self, tmp_path):
        """Test that unicode filenames are handled correctly."""
        test_file = tmp_path / "tëst_文件.txt"
        test_file.write_text("content")

        validated = validate_path_security(test_file)
        assert validated == test_file

        file_size = enforce_file_size_limit(test_file)
        assert file_size == 7

    def test_very_long_filepath(self, tmp_path):
        """Test handling of very long file paths."""
        # Create nested directories
        long_path = tmp_path
        for i in range(10):
            long_path = long_path / f"subdir_{i}"
        long_path.mkdir(parents=True)

        test_file = long_path / "test.txt"
        test_file.write_text("content")

        validated = validate_path_security(test_file)
        assert validated == test_file

    def test_special_characters_in_filename(self, tmp_path):
        """Test filenames with special characters."""
        # Different OSes allow different characters
        test_file = tmp_path / "file_with-special.chars_123.txt"
        test_file.write_text("content")

        validated = validate_path_security(test_file)
        assert validated == test_file

    def test_hidden_file(self, tmp_path):
        """Test that hidden files (starting with .) are handled."""
        hidden_file = tmp_path / ".hidden"
        hidden_file.write_text("content")

        validated = validate_path_security(hidden_file)
        assert validated == hidden_file

        file_size = enforce_file_size_limit(hidden_file)
        assert file_size == 7

    def test_multiple_dot_components(self, tmp_path):
        """Test paths with multiple .. components."""
        base_dir = tmp_path / "a" / "b" / "c"
        base_dir.mkdir(parents=True)

        test_file = base_dir / "test.txt"
        test_file.write_text("content")

        # Path that goes up and down but stays within tmp_path
        tricky_path = base_dir / ".." / ".." / ".." / "a" / "b" / "c" / "test.txt"

        validated = validate_path_security(tricky_path)
        assert validated == test_file


class TestSecurityIntegration:
    """Integration tests simulating real-world security scenarios."""

    def test_safe_repository_analysis(self, tmp_path):
        """Test analyzing files within a safe repository."""
        repo_dir = tmp_path / "repo"
        repo_dir.mkdir()

        src_dir = repo_dir / "src"
        src_dir.mkdir()

        file1 = src_dir / "module1.py"
        file1.write_text("def foo(): pass")

        file2 = src_dir / "module2.py"
        file2.write_text("def bar(): pass")

        # Validate both files with repo as base
        for file in [file1, file2]:
            validated, size = validate_file_for_analysis(
                file,
                allowed_base=repo_dir,
                max_size=1024 * 1024,  # 1MB
            )
            assert validated.exists()
            assert size > 0

    def test_prevent_reading_system_files(self, tmp_path):
        """Test that attempts to read system files are blocked."""
        repo_dir = tmp_path / "repo"
        repo_dir.mkdir()

        # Simulate attempt to read /etc/passwd or similar
        system_file = Path("/etc/hosts")  # Exists on Unix-like systems

        if system_file.exists():
            with pytest.raises(PathSecurityError):
                validate_file_for_analysis(
                    system_file,
                    allowed_base=repo_dir,
                )

    def test_prevent_zip_bomb_scenario(self, tmp_path):
        """Test that extremely large files are rejected."""
        # Simulate a "zip bomb" or extremely large generated file
        large_file = tmp_path / "potential_bomb.txt"

        # Write a file larger than 100MB limit
        # We'll write in chunks to avoid memory issues in test
        chunk_size = 1024 * 1024  # 1MB chunks
        num_chunks = 101  # Total: 101MB

        with open(large_file, "wb") as f:
            for _ in range(num_chunks):
                f.write(b"x" * chunk_size)

        # Should be rejected
        with pytest.raises(FileSizeError, match="exceeds maximum of 100.00MB"):
            validate_file_for_analysis(large_file)
