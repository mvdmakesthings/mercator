"""
Unit tests for git utility functions.

Tests cover repository detection, git command execution, path handling,
and error conditions including timeouts and missing git executable.
"""

import subprocess
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from code_analysis.utils.git_utils import (
    find_project_root,
    get_relative_path,
    is_git_repo,
    run_git_command,
)


class TestIsGitRepo:
    """Tests for is_git_repo function."""

    def test_valid_git_repo(self):
        """Test detection of valid git repository."""
        mock_result = Mock()
        mock_result.returncode = 0

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = is_git_repo("/path/to/repo")

            assert result is True
            mock_run.assert_called_once_with(
                ["git", "-C", "/path/to/repo", "rev-parse", "--git-dir"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )

    def test_non_git_directory(self):
        """Test detection of non-git directory."""
        mock_result = Mock()
        mock_result.returncode = 128  # Git error code for not a repo

        with patch("subprocess.run", return_value=mock_result):
            result = is_git_repo("/path/to/non-repo")

            assert result is False

    def test_git_not_installed(self):
        """Test handling when git executable is not found."""
        with patch("subprocess.run", side_effect=FileNotFoundError):
            result = is_git_repo("/path/to/repo")

            assert result is False

    def test_git_command_timeout(self):
        """Test handling of git command timeout."""
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("git", 2)):
            result = is_git_repo("/path/to/repo")

            assert result is False

    def test_permission_error(self):
        """Test handling of permission errors."""
        with patch("subprocess.run", side_effect=PermissionError("Access denied")):
            result = is_git_repo("/path/to/repo")

            assert result is False

    def test_generic_exception(self):
        """Test handling of unexpected exceptions."""
        with patch("subprocess.run", side_effect=RuntimeError("Unexpected error")):
            result = is_git_repo("/path/to/repo")

            assert result is False


class TestRunGitCommand:
    """Tests for run_git_command function."""

    def test_successful_command(self):
        """Test successful git command execution."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "commit abc123\n"

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = run_git_command(["log", "-1", "--format=%H"], "/path/to/repo")

            assert result == "commit abc123\n"
            mock_run.assert_called_once_with(
                ["git", "-C", "/path/to/repo", "log", "-1", "--format=%H"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )

    def test_custom_timeout(self):
        """Test git command with custom timeout."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "output"

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = run_git_command(["status"], "/path/to/repo", timeout=5)

            assert result == "output"
            # Verify timeout parameter was passed
            call_kwargs = mock_run.call_args[1]
            assert call_kwargs["timeout"] == 5

    def test_failed_command(self):
        """Test handling of failed git command."""
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stderr = "fatal: not a git repository"

        with patch("subprocess.run", return_value=mock_result):
            result = run_git_command(["status"], "/path/to/repo")

            assert result is None

    def test_git_not_installed(self):
        """Test handling when git is not installed."""
        with patch("subprocess.run", side_effect=FileNotFoundError):
            result = run_git_command(["status"], "/path/to/repo")

            assert result is None

    def test_command_timeout(self):
        """Test handling of command timeout."""
        with patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired("git", 10)
        ):
            result = run_git_command(["log"], "/path/to/repo")

            assert result is None

    def test_generic_exception(self):
        """Test handling of unexpected exceptions."""
        with patch("subprocess.run", side_effect=RuntimeError("Unexpected error")):
            result = run_git_command(["status"], "/path/to/repo")

            assert result is None

    def test_empty_args_list(self):
        """Test with empty args list."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = ""

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = run_git_command([], "/path/to/repo")

            assert result == ""
            # Verify git was called with just -C flag
            call_args = mock_run.call_args[0][0]
            assert call_args == ["git", "-C", "/path/to/repo"]

    def test_complex_git_command(self):
        """Test with complex git command with multiple args."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "file.txt\n"

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = run_git_command(
                ["diff", "--name-only", "HEAD~1", "HEAD"], "/path/to/repo"
            )

            assert result == "file.txt\n"
            call_args = mock_run.call_args[0][0]
            assert call_args == [
                "git",
                "-C",
                "/path/to/repo",
                "diff",
                "--name-only",
                "HEAD~1",
                "HEAD",
            ]


class TestFindProjectRoot:
    """Tests for find_project_root function."""

    def test_file_in_repo_root(self, tmp_path):
        """Test finding root when file is in repository root."""
        # Create .git directory
        git_dir = tmp_path / ".git"
        git_dir.mkdir()

        # Create a file in the root
        test_file = tmp_path / "test.py"
        test_file.touch()

        result = find_project_root(str(test_file))
        assert result == str(tmp_path)

    def test_file_in_subdirectory(self, tmp_path):
        """Test finding root when file is in a subdirectory."""
        # Create .git directory at root
        git_dir = tmp_path / ".git"
        git_dir.mkdir()

        # Create nested directory structure
        subdir = tmp_path / "src" / "module"
        subdir.mkdir(parents=True)
        test_file = subdir / "test.py"
        test_file.touch()

        result = find_project_root(str(test_file))
        assert result == str(tmp_path)

    def test_directory_path(self, tmp_path):
        """Test with directory path instead of file path."""
        # Create .git directory at root
        git_dir = tmp_path / ".git"
        git_dir.mkdir()

        # Create subdirectory
        subdir = tmp_path / "src"
        subdir.mkdir()

        result = find_project_root(str(subdir))
        assert result == str(tmp_path)

    def test_no_git_repo_file(self, tmp_path):
        """Test when no git repository exists - file path."""
        test_file = tmp_path / "test.py"
        test_file.touch()

        result = find_project_root(str(test_file))
        # Should return the parent directory (tmp_path)
        assert result == str(tmp_path)

    def test_no_git_repo_directory(self, tmp_path):
        """Test when no git repository exists - directory path."""
        subdir = tmp_path / "src"
        subdir.mkdir()

        result = find_project_root(str(subdir))
        # Should return the directory itself
        assert result == str(subdir)

    def test_nested_git_repos(self, tmp_path):
        """Test with nested git repositories (finds closest)."""
        # Create outer .git
        outer_git = tmp_path / ".git"
        outer_git.mkdir()

        # Create inner .git
        inner_dir = tmp_path / "submodule"
        inner_dir.mkdir()
        inner_git = inner_dir / ".git"
        inner_git.mkdir()

        # Create file in inner repo
        test_file = inner_dir / "test.py"
        test_file.touch()

        result = find_project_root(str(test_file))
        # Should find the closest .git (inner repo)
        assert result == str(inner_dir)

    def test_deeply_nested_structure(self, tmp_path):
        """Test with deeply nested directory structure."""
        # Create .git at root
        git_dir = tmp_path / ".git"
        git_dir.mkdir()

        # Create deep nesting
        deep_dir = tmp_path / "a" / "b" / "c" / "d" / "e"
        deep_dir.mkdir(parents=True)
        test_file = deep_dir / "test.py"
        test_file.touch()

        result = find_project_root(str(test_file))
        assert result == str(tmp_path)


class TestGetRelativePath:
    """Tests for get_relative_path function."""

    def test_file_in_repo_root(self, tmp_path):
        """Test relative path for file in repository root."""
        test_file = tmp_path / "test.py"
        test_file.touch()

        result = get_relative_path(str(test_file), str(tmp_path))
        assert result == "test.py"

    def test_file_in_subdirectory(self, tmp_path):
        """Test relative path for file in subdirectory."""
        subdir = tmp_path / "src" / "module"
        subdir.mkdir(parents=True)
        test_file = subdir / "test.py"
        test_file.touch()

        result = get_relative_path(str(test_file), str(tmp_path))
        assert result == str(Path("src") / "module" / "test.py")

    def test_deeply_nested_file(self, tmp_path):
        """Test relative path for deeply nested file."""
        deep_dir = tmp_path / "a" / "b" / "c" / "d"
        deep_dir.mkdir(parents=True)
        test_file = deep_dir / "test.py"
        test_file.touch()

        result = get_relative_path(str(test_file), str(tmp_path))
        assert result == str(Path("a") / "b" / "c" / "d" / "test.py")

    def test_file_outside_repo(self, tmp_path):
        """Test when file is outside repository (returns original path)."""
        repo_root = tmp_path / "repo"
        repo_root.mkdir()

        outside_file = tmp_path / "outside" / "test.py"
        outside_file.parent.mkdir()
        outside_file.touch()

        result = get_relative_path(str(outside_file), str(repo_root))
        # Should return original absolute path
        assert result == str(outside_file)

    def test_with_symlinks(self, tmp_path):
        """Test handling of symlinks in paths."""
        # Create actual directory
        actual_dir = tmp_path / "actual"
        actual_dir.mkdir()
        test_file = actual_dir / "test.py"
        test_file.touch()

        # Create symlink to directory
        link_dir = tmp_path / "link"
        link_dir.symlink_to(actual_dir)

        # Use symlink path as file path
        result = get_relative_path(str(link_dir / "test.py"), str(tmp_path))

        # Should resolve symlink and return relative path
        # Path.resolve() will resolve symlinks
        assert "test.py" in result

    def test_same_directory(self, tmp_path):
        """Test when file and repo root are the same directory."""
        result = get_relative_path(str(tmp_path), str(tmp_path))
        assert result == "."

    def test_windows_style_paths(self, tmp_path):
        """Test with Windows-style paths (backslashes)."""
        subdir = tmp_path / "src"
        subdir.mkdir()
        test_file = subdir / "test.py"
        test_file.touch()

        # Path normalization should handle this
        result = get_relative_path(str(test_file), str(tmp_path))
        # Should work regardless of platform
        assert "test.py" in result
        assert "src" in result

    def test_case_sensitivity(self, tmp_path):
        """Test path handling with different cases."""
        subdir = tmp_path / "SRC"
        subdir.mkdir()
        test_file = subdir / "Test.py"
        test_file.touch()

        result = get_relative_path(str(test_file), str(tmp_path))
        # Should preserve case
        assert "SRC" in result or "src" in result  # Platform dependent
        assert "Test.py" in result or "test.py" in result


class TestEdgeCases:
    """Tests for edge cases and integration scenarios."""

    def test_is_git_repo_with_relative_path(self):
        """Test is_git_repo with relative path."""
        mock_result = Mock()
        mock_result.returncode = 0

        with patch("subprocess.run", return_value=mock_result):
            result = is_git_repo("./relative/path")

            assert result is True

    def test_run_git_command_with_special_characters(self):
        """Test git command with special characters in args."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "output"

        with patch("subprocess.run", return_value=mock_result):
            result = run_git_command(
                ["commit", "-m", "Fix: special chars !@#$%"], "/repo"
            )

            assert result == "output"

    def test_find_project_root_with_nonexistent_path(self):
        """Test find_project_root with path that doesn't exist."""
        # Path.resolve() should handle non-existent paths
        result = find_project_root("/nonexistent/path/to/file.py")

        # Should return a resolved path (even if it doesn't exist)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_get_relative_path_with_trailing_slash(self, tmp_path):
        """Test get_relative_path with trailing slash in repo_root."""
        test_file = tmp_path / "test.py"
        test_file.touch()

        # Add trailing slash
        repo_root_with_slash = str(tmp_path) + "/"

        result = get_relative_path(str(test_file), repo_root_with_slash)
        assert result == "test.py"

    def test_integration_find_and_get_relative(self, tmp_path):
        """Test integration of find_project_root and get_relative_path."""
        # Create git repo structure
        git_dir = tmp_path / ".git"
        git_dir.mkdir()

        subdir = tmp_path / "src"
        subdir.mkdir()
        test_file = subdir / "module.py"
        test_file.touch()

        # Find root and get relative path
        repo_root = find_project_root(str(test_file))
        relative_path = get_relative_path(str(test_file), repo_root)

        assert repo_root == str(tmp_path)
        assert relative_path == str(Path("src") / "module.py")


class TestTemporalCouplingGitUtils:
    """Test git utilities for temporal coupling detection."""

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_commit_history_success(self, mock_run):
        """Test getting commit history successfully."""
        mock_run.return_value = "abc123\ndef456\nghi789"

        from code_analysis.utils.git_utils import get_commit_history

        commits = get_commit_history("/repo", months=6)

        assert commits == ["abc123", "def456", "ghi789"]
        mock_run.assert_called_once_with(
            ["log", "--format=%H", "--since=6.months.ago"],
            repo_root="/repo",
            timeout=30,
        )

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_commit_history_empty(self, mock_run):
        """Test getting commit history when no commits found."""
        mock_run.return_value = ""

        from code_analysis.utils.git_utils import get_commit_history

        commits = get_commit_history("/repo", months=3)

        assert commits == []

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_commit_history_failure(self, mock_run):
        """Test getting commit history when git command fails."""
        mock_run.return_value = None

        from code_analysis.utils.git_utils import get_commit_history

        commits = get_commit_history("/repo")

        assert commits == []

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_commit_history_custom_months(self, mock_run):
        """Test getting commit history with custom time period."""
        mock_run.return_value = "abc123"

        from code_analysis.utils.git_utils import get_commit_history

        commits = get_commit_history("/repo", months=12)

        mock_run.assert_called_once_with(
            ["log", "--format=%H", "--since=12.months.ago"],
            repo_root="/repo",
            timeout=30,
        )

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_commit_history_with_blank_lines(self, mock_run):
        """Test getting commit history filters out blank lines."""
        mock_run.return_value = "abc123\n\ndef456\n\n\nghi789\n"

        from code_analysis.utils.git_utils import get_commit_history

        commits = get_commit_history("/repo")

        assert commits == ["abc123", "def456", "ghi789"]

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_files_in_commit_success(self, mock_run):
        """Test getting files changed in a commit."""
        mock_run.return_value = "src/main.py\nsrc/utils.py\ntests/test_main.py"

        from code_analysis.utils.git_utils import get_files_in_commit

        files = get_files_in_commit("abc123", "/repo")

        assert files == ["src/main.py", "src/utils.py", "tests/test_main.py"]
        mock_run.assert_called_once_with(
            ["diff-tree", "--no-commit-id", "--name-only", "-r", "abc123"],
            repo_root="/repo",
            timeout=10,
        )

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_files_in_commit_empty(self, mock_run):
        """Test getting files when commit has no files."""
        mock_run.return_value = ""

        from code_analysis.utils.git_utils import get_files_in_commit

        files = get_files_in_commit("abc123", "/repo")

        assert files == []

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_files_in_commit_failure(self, mock_run):
        """Test getting files when git command fails."""
        mock_run.return_value = None

        from code_analysis.utils.git_utils import get_files_in_commit

        files = get_files_in_commit("abc123", "/repo")

        assert files == []

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_files_in_commit_with_blank_lines(self, mock_run):
        """Test getting files filters out blank lines."""
        mock_run.return_value = "src/a.py\n\nsrc/b.py\n\n"

        from code_analysis.utils.git_utils import get_files_in_commit

        files = get_files_in_commit("abc123", "/repo")

        assert files == ["src/a.py", "src/b.py"]

    @patch("code_analysis.utils.git_utils.run_git_command")
    def test_get_files_in_commit_single_file(self, mock_run):
        """Test getting files when commit has only one file."""
        mock_run.return_value = "README.md"

        from code_analysis.utils.git_utils import get_files_in_commit

        files = get_files_in_commit("def456", "/repo")

        assert files == ["README.md"]
