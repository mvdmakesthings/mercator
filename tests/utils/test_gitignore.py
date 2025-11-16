"""
Tests for gitignore pattern parsing and matching.
"""
import os
from pathlib import Path

import pytest

from code_analysis.utils.gitignore import parse_gitignore, is_ignored


class TestParseGitignore:
    """Test parsing of .gitignore files."""

    def test_parse_gitignore_with_valid_patterns(self, tmp_path: Path) -> None:
        """Test parsing a .gitignore file with valid patterns."""
        gitignore_path = tmp_path / ".gitignore"
        gitignore_path.write_text(
            "*.pyc\n"
            "__pycache__/\n"
            "*.log\n"
            ".env\n"
            "dist/\n"
            "build/\n"
        )

        patterns = parse_gitignore(str(gitignore_path))

        assert len(patterns) == 6
        assert "*.pyc" in patterns
        assert "__pycache__/" in patterns
        assert "*.log" in patterns
        assert ".env" in patterns
        assert "dist/" in patterns
        assert "build/" in patterns

    def test_parse_gitignore_with_comments(self, tmp_path: Path) -> None:
        """Test parsing a .gitignore file with comments."""
        gitignore_path = tmp_path / ".gitignore"
        gitignore_path.write_text(
            "# Python files\n"
            "*.pyc\n"
            "# Build artifacts\n"
            "build/\n"
            "# Environment\n"
            ".env\n"
        )

        patterns = parse_gitignore(str(gitignore_path))

        assert len(patterns) == 3
        assert "*.pyc" in patterns
        assert "build/" in patterns
        assert ".env" in patterns
        # Comments should not be included
        assert "# Python files" not in patterns
        assert "# Build artifacts" not in patterns

    def test_parse_gitignore_with_empty_lines(self, tmp_path: Path) -> None:
        """Test parsing a .gitignore file with empty lines."""
        gitignore_path = tmp_path / ".gitignore"
        gitignore_path.write_text(
            "*.pyc\n"
            "\n"
            "build/\n"
            "\n"
            "\n"
            ".env\n"
        )

        patterns = parse_gitignore(str(gitignore_path))

        assert len(patterns) == 3
        assert "*.pyc" in patterns
        assert "build/" in patterns
        assert ".env" in patterns

    def test_parse_gitignore_with_whitespace(self, tmp_path: Path) -> None:
        """Test parsing a .gitignore file with leading/trailing whitespace."""
        gitignore_path = tmp_path / ".gitignore"
        gitignore_path.write_text(
            "  *.pyc  \n"
            "\t\tbuild/\t\n"
            " .env\n"
        )

        patterns = parse_gitignore(str(gitignore_path))

        assert len(patterns) == 3
        assert "*.pyc" in patterns
        assert "build/" in patterns
        assert ".env" in patterns

    def test_parse_gitignore_missing_file(self, tmp_path: Path) -> None:
        """Test parsing a non-existent .gitignore file returns empty list."""
        gitignore_path = tmp_path / "nonexistent" / ".gitignore"

        patterns = parse_gitignore(str(gitignore_path))

        assert patterns == []

    def test_parse_gitignore_empty_file(self, tmp_path: Path) -> None:
        """Test parsing an empty .gitignore file."""
        gitignore_path = tmp_path / ".gitignore"
        gitignore_path.write_text("")

        patterns = parse_gitignore(str(gitignore_path))

        assert patterns == []


class TestIsIgnored:
    """Test file ignore pattern matching."""

    def test_is_ignored_with_wildcard_patterns(self, tmp_path: Path) -> None:
        """Test ignoring files with wildcard patterns."""
        patterns = ["*.pyc", "*.log"]
        root_dir = str(tmp_path)

        # Create some test files
        (tmp_path / "src").mkdir()
        test_file_pyc = tmp_path / "src" / "test.pyc"
        test_file_log = tmp_path / "app.log"
        test_file_py = tmp_path / "src" / "main.py"

        test_file_pyc.touch()
        test_file_log.touch()
        test_file_py.touch()

        assert is_ignored(str(test_file_pyc), patterns, root_dir) is True
        assert is_ignored(str(test_file_log), patterns, root_dir) is True
        assert is_ignored(str(test_file_py), patterns, root_dir) is False

    def test_is_ignored_with_directory_patterns(self, tmp_path: Path) -> None:
        """Test ignoring files in directories with trailing slash pattern."""
        patterns = ["__pycache__/", "build/", "dist/"]
        root_dir = str(tmp_path)

        # Create directory structure
        (tmp_path / "__pycache__").mkdir()
        (tmp_path / "build").mkdir()
        (tmp_path / "src").mkdir()

        cache_file = tmp_path / "__pycache__" / "module.pyc"
        build_file = tmp_path / "build" / "output.exe"
        src_file = tmp_path / "src" / "main.py"

        cache_file.touch()
        build_file.touch()
        src_file.touch()

        assert is_ignored(str(cache_file), patterns, root_dir) is True
        assert is_ignored(str(build_file), patterns, root_dir) is True
        assert is_ignored(str(src_file), patterns, root_dir) is False

    def test_is_ignored_tests_directory_default(self, tmp_path: Path) -> None:
        """Test that 'tests' directory is ignored by default."""
        patterns: list = []
        root_dir = str(tmp_path)

        # Create directory structure
        (tmp_path / "tests").mkdir()
        (tmp_path / "src").mkdir()
        (tmp_path / "lib" / "tests").mkdir(parents=True)

        test_file = tmp_path / "tests" / "test_module.py"
        src_file = tmp_path / "src" / "main.py"
        nested_test = tmp_path / "lib" / "tests" / "test_lib.py"

        test_file.touch()
        src_file.touch()
        nested_test.touch()

        # Files in 'tests' directories should be ignored by default
        assert is_ignored(str(test_file), patterns, root_dir) is True
        assert is_ignored(str(nested_test), patterns, root_dir) is True
        # Files not in 'tests' should not be ignored
        assert is_ignored(str(src_file), patterns, root_dir) is False

    def test_is_ignored_with_glob_patterns(self, tmp_path: Path) -> None:
        """Test ignoring files with complex glob patterns."""
        patterns = ["**/cache/*", "**/*.tmp", "logs/**"]
        root_dir = str(tmp_path)

        # Create directory structure
        (tmp_path / "src" / "cache").mkdir(parents=True)
        (tmp_path / "logs" / "archive").mkdir(parents=True)
        (tmp_path / "data").mkdir()

        cache_file = tmp_path / "src" / "cache" / "data.dat"
        tmp_file = tmp_path / "data" / "temp.tmp"
        log_file = tmp_path / "logs" / "app.log"
        normal_file = tmp_path / "data" / "normal.txt"

        cache_file.touch()
        tmp_file.touch()
        log_file.touch()
        normal_file.touch()

        assert is_ignored(str(cache_file), patterns, root_dir) is True
        assert is_ignored(str(tmp_file), patterns, root_dir) is True
        assert is_ignored(str(log_file), patterns, root_dir) is True
        assert is_ignored(str(normal_file), patterns, root_dir) is False

    def test_is_ignored_with_specific_files(self, tmp_path: Path) -> None:
        """Test ignoring specific files by name."""
        patterns = [".env", "*/secrets.json", "config.local.yml"]
        root_dir = str(tmp_path)

        # Create files
        (tmp_path / "src").mkdir()
        env_file = tmp_path / ".env"
        secrets_file = tmp_path / "src" / "secrets.json"
        config_file = tmp_path / "config.local.yml"
        normal_file = tmp_path / "config.yml"

        env_file.touch()
        secrets_file.touch()
        config_file.touch()
        normal_file.touch()

        assert is_ignored(str(env_file), patterns, root_dir) is True
        assert is_ignored(str(secrets_file), patterns, root_dir) is True
        assert is_ignored(str(config_file), patterns, root_dir) is True
        assert is_ignored(str(normal_file), patterns, root_dir) is False

    def test_is_ignored_with_nested_directories(self, tmp_path: Path) -> None:
        """Test ignoring files in nested directory structures."""
        patterns = ["*/node_modules/*", "*.pyc"]
        root_dir = str(tmp_path)

        # Create nested structure
        (tmp_path / "project" / "node_modules" / "package").mkdir(parents=True)
        (tmp_path / "project" / "src").mkdir(parents=True)

        node_file = tmp_path / "project" / "node_modules" / "package" / "index.js"
        pyc_file = tmp_path / "project" / "src" / "module.pyc"
        py_file = tmp_path / "project" / "src" / "module.py"

        node_file.touch()
        pyc_file.touch()
        py_file.touch()

        assert is_ignored(str(node_file), patterns, root_dir) is True
        assert is_ignored(str(pyc_file), patterns, root_dir) is True
        assert is_ignored(str(py_file), patterns, root_dir) is False

    def test_is_ignored_with_absolute_and_relative_paths(self, tmp_path: Path) -> None:
        """Test that both absolute and relative path matching works."""
        patterns = ["*.log", "cache/"]
        root_dir = str(tmp_path)

        # Create files
        (tmp_path / "cache").mkdir()
        log_file = tmp_path / "app.log"
        cache_file = tmp_path / "cache" / "data.txt"

        log_file.touch()
        cache_file.touch()

        # Test with absolute paths
        assert is_ignored(str(log_file.absolute()), patterns, root_dir) is True
        assert is_ignored(str(cache_file.absolute()), patterns, root_dir) is True

    def test_is_ignored_empty_patterns(self, tmp_path: Path) -> None:
        """Test that files are not ignored with empty pattern list (except tests)."""
        patterns: list = []
        root_dir = str(tmp_path)

        # Create a file outside tests directory
        (tmp_path / "src").mkdir()
        src_file = tmp_path / "src" / "main.py"
        src_file.touch()

        # Should not be ignored (no patterns and not in tests)
        assert is_ignored(str(src_file), patterns, root_dir) is False

    def test_is_ignored_with_multiple_matching_patterns(self, tmp_path: Path) -> None:
        """Test that file is ignored if it matches any pattern."""
        patterns = ["*.pyc", "*.pyo", "__pycache__/*"]
        root_dir = str(tmp_path)

        # Create a file that matches multiple patterns
        (tmp_path / "__pycache__").mkdir()
        test_file = tmp_path / "__pycache__" / "test.pyc"
        test_file.touch()

        # Should be ignored (matches both __pycache__/* and *.pyc)
        assert is_ignored(str(test_file), patterns, root_dir) is True
