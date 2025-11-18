"""
Git Utilities for Repository Operations.

This module provides helper functions for interacting with git repositories,
including repository detection, git command execution, and path handling.
"""

import logging
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)


def is_git_repo(path: str) -> bool:
    """
    Check if a directory is a git repository.

    Uses `git rev-parse --git-dir` to determine if the given path is within
    a git repository. Handles errors gracefully, returning False if git is
    not installed, the path is not a repository, or if the command times out.

    Args:
        path: Path to the directory to check

    Returns:
        True if the path is within a git repository, False otherwise

    Example:
        >>> if is_git_repo("/path/to/project"):
        >>>     print("This is a git repository")
    """
    try:
        result = subprocess.run(
            ["git", "-C", path, "rev-parse", "--git-dir"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        return result.returncode == 0
    except FileNotFoundError:
        # Git not installed
        logger.debug("Git executable not found")
        return False
    except subprocess.TimeoutExpired:
        # Command timed out
        logger.debug(f"Git command timed out checking repository at {path}")
        return False
    except Exception as e:
        # JUSTIFICATION: Catching broad Exception here is intentional for resilience.
        # Git repository checks can fail in many unpredictable ways:
        # - Filesystem permission issues beyond OSError
        # - Corrupted git repositories with internal git errors
        # - Platform-specific subprocess errors
        # - Unicode/encoding errors in git output
        # This is a best-effort check; failures should not crash analysis.
        logger.debug(f"Error checking git repository at {path}: {e}")
        return False


def run_git_command(
    args: List[str], repo_root: str, timeout: int = 10
) -> Optional[str]:
    """
    Execute a git command safely with timeout.

    Runs a git command in the specified repository root directory with
    a configurable timeout. Returns the command's stdout if successful,
    or None if the command fails, times out, or git is not available.

    Args:
        args: List of git command arguments (e.g., ["status", "--porcelain"])
        repo_root: Path to the repository root directory
        timeout: Maximum time to wait for command completion in seconds (default: 10)

    Returns:
        Command stdout as string if successful, None otherwise

    Example:
        >>> output = run_git_command(["log", "-1", "--format=%H"], "/path/to/repo")
        >>> if output:
        >>>     commit_hash = output.strip()
    """
    try:
        result = subprocess.run(
            ["git", "-C", repo_root] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if result.returncode == 0:
            return result.stdout
        else:
            logger.debug(
                f"Git command failed with exit code {result.returncode}: "
                f"git {' '.join(args)}\nStderr: {result.stderr.strip()}"
            )
            return None
    except FileNotFoundError:
        logger.debug("Git executable not found")
        return None
    except subprocess.TimeoutExpired:
        logger.debug(
            f"Git command timed out after {timeout}s: git {' '.join(args)}"
        )
        return None
    except Exception as e:
        # JUSTIFICATION: Catching broad Exception here is intentional for resilience.
        # Git commands can fail in many unpredictable ways:
        # - Encoding errors in git output (non-UTF8 commit messages, filenames)
        # - Platform-specific subprocess errors
        # - Git internal errors from corrupted repositories
        # - Signal handling and process termination edge cases
        # Return None to allow analysis to continue with degraded git features.
        logger.debug(f"Error running git command 'git {' '.join(args)}': {e}")
        return None


def find_project_root(filepath: str) -> str:
    """
    Find the git repository root by walking up from the given file path.

    Traverses parent directories looking for a `.git` directory. If found,
    returns the repository root. If not found (reached filesystem root),
    returns the parent directory of the original file path.

    Args:
        filepath: Path to a file or directory to start searching from

    Returns:
        Repository root path if found, otherwise the parent directory of filepath

    Example:
        >>> root = find_project_root("/path/to/repo/src/module.py")
        >>> # Returns "/path/to/repo" if .git exists there
    """
    path = Path(filepath).resolve()

    # If it's a file, start from its parent directory
    if path.is_file():
        path = path.parent

    # Walk up the directory tree
    current = path
    while current != current.parent:  # Stop at filesystem root
        git_dir = current / ".git"
        if git_dir.exists():
            return str(current)
        current = current.parent

    # No git repo found, return the original path's parent
    return str(path)


def get_relative_path(file_path: str, repo_root: str) -> str:
    """
    Convert an absolute file path to a repository-relative path.

    Attempts to create a relative path from the repository root to the file.
    If the file is outside the repository (ValueError), returns the original
    absolute path unchanged.

    Args:
        file_path: Absolute path to the file
        repo_root: Absolute path to the repository root

    Returns:
        Relative path from repo_root to file_path, or original file_path if
        the file is outside the repository

    Example:
        >>> rel_path = get_relative_path(
        >>>     "/home/user/repo/src/main.py",
        >>>     "/home/user/repo"
        >>> )
        >>> # Returns "src/main.py"
    """
    try:
        file_path_obj = Path(file_path).resolve()
        repo_root_obj = Path(repo_root).resolve()
        relative_path = file_path_obj.relative_to(repo_root_obj)
        return str(relative_path)
    except ValueError:
        # File is outside the repository
        logger.debug(
            f"File {file_path} is outside repository root {repo_root}, "
            "returning original path"
        )
        return file_path


def get_file_churn(file_path: str, repo_root: str, months: int = 6) -> int:
    """
    Calculate file churn (commit count) in the last N months.

    File churn indicates how frequently a file changes. High churn may indicate:
    - Active development
    - Unstable requirements
    - Bug-prone code
    - Lack of abstraction

    Args:
        file_path: Absolute path to file
        repo_root: Repository root directory
        months: Number of months to look back (default: 6)

    Returns:
        Number of commits affecting the file, or 0 if git command fails

    Example:
        >>> churn = get_file_churn("/repo/src/file.py", "/repo", months=6)
        >>> if churn > 50:
        >>>     print("High churn file - possible hotspot")
    """
    relative_path = get_relative_path(file_path, repo_root)
    since_date = f"{months}.months.ago"

    output = run_git_command(
        ["log", "--oneline", f"--since={since_date}", "--", relative_path],
        repo_root=repo_root,
        timeout=10,
    )

    if output is None:
        return 0

    # Count non-empty lines (each line = 1 commit)
    lines = [line for line in output.strip().split("\n") if line.strip()]
    return len(lines)


def get_contributor_count(file_path: str, repo_root: str) -> int:
    """
    Count unique contributors (authors) who modified the file.

    Contributor count indicates knowledge distribution. High count may indicate:
    - Shared ownership (good for bus factor)
    - Lack of clear ownership (bad for accountability)
    - Complex or critical code (many people need to touch it)

    Args:
        file_path: Absolute path to file
        repo_root: Repository root directory

    Returns:
        Number of unique authors, or 0 if git command fails

    Example:
        >>> contributors = get_contributor_count("/repo/core.py", "/repo")
        >>> if contributors > 10:
        >>>     print("Many contributors - shared ownership")
    """
    relative_path = get_relative_path(file_path, repo_root)

    output = run_git_command(
        ["log", "--format=%an", "--", relative_path],
        repo_root=repo_root,
        timeout=10,
    )

    if output is None:
        return 0

    # Extract unique author names
    authors = {line.strip() for line in output.split("\n") if line.strip()}
    return len(authors)


def get_file_age_days(file_path: str, repo_root: str) -> int:
    """
    Calculate file age in days since first commit.

    File age indicates code maturity. Very old files may be:
    - Stable and well-tested
    - Legacy code needing modernization
    - Forgotten technical debt

    Args:
        file_path: Absolute path to file
        repo_root: Repository root directory

    Returns:
        Age in days, or 0 if git command fails or file not in history

    Example:
        >>> age = get_file_age_days("/repo/old_module.py", "/repo")
        >>> if age > 1825:  # 5 years
        >>>     print("Legacy code - consider modernization review")
    """
    relative_path = get_relative_path(file_path, repo_root)

    output = run_git_command(
        ["log", "--reverse", "--format=%ct", "--max-count=1", "--", relative_path],
        repo_root=repo_root,
        timeout=10,
    )

    if output is None or not output.strip():
        return 0

    try:
        # Parse Unix timestamp
        timestamp = int(output.strip())
        first_commit_date = datetime.fromtimestamp(timestamp)
        age = datetime.now() - first_commit_date
        return age.days
    except (ValueError, OSError) as e:
        logger.debug(f"Failed to parse git timestamp for {file_path}: {e}")
        return 0


def count_recent_commits(file_path: str, repo_root: str, days: int = 30) -> int:
    """
    Count commits to file in the last N days.

    Recent commit count indicates current activity level. High recent activity may mean:
    - Active feature development
    - Bug fixing cycles
    - Unstable code

    Args:
        file_path: Absolute path to file
        repo_root: Repository root directory
        days: Number of days to look back (default: 30)

    Returns:
        Number of commits in time window, or 0 if git command fails

    Example:
        >>> recent = count_recent_commits("/repo/hotspot.py", "/repo", days=30)
        >>> if recent > 10:
        >>>     print("Very active file - current development focus")
    """
    relative_path = get_relative_path(file_path, repo_root)
    since_date = f"{days}.days.ago"

    output = run_git_command(
        ["log", "--oneline", f"--since={since_date}", "--", relative_path],
        repo_root=repo_root,
        timeout=10,
    )

    if output is None:
        return 0

    # Count non-empty lines (each line = 1 commit)
    lines = [line for line in output.strip().split("\n") if line.strip()]
    return len(lines)


def get_commit_history(repo_root: str, months: int = 6) -> List[str]:
    """
    Get list of commit hashes in the last N months.

    Retrieves commit hashes for temporal coupling analysis. Each commit represents
    a unit of change where multiple files may have been modified together.

    Args:
        repo_root: Repository root directory
        months: Number of months to look back (default: 6)

    Returns:
        List of commit hashes (strings), or empty list if git command fails

    Example:
        >>> commits = get_commit_history("/repo", months=6)
        >>> print(f"Analyzing {len(commits)} commits")
    """
    since_date = f"{months}.months.ago"

    output = run_git_command(
        ["log", "--format=%H", f"--since={since_date}"],
        repo_root=repo_root,
        timeout=30,  # Longer timeout for large repos
    )

    if output is None:
        return []

    # Extract commit hashes (one per line)
    commits = [line.strip() for line in output.split("\n") if line.strip()]
    return commits


def get_files_in_commit(commit_hash: str, repo_root: str) -> List[str]:
    """
    Get list of files changed in a specific commit.

    Retrieves the relative paths of all files modified in the given commit.
    This is used for temporal coupling detection to identify files that
    change together.

    Args:
        commit_hash: Git commit hash
        repo_root: Repository root directory

    Returns:
        List of relative file paths changed in the commit, or empty list if
        git command fails

    Example:
        >>> files = get_files_in_commit("abc123", "/repo")
        >>> if len(files) > 20:
        >>>     print("Large commit - many files changed together")
    """
    output = run_git_command(
        ["diff-tree", "--no-commit-id", "--name-only", "-r", commit_hash],
        repo_root=repo_root,
        timeout=10,
    )

    if output is None:
        return []

    # Extract file paths (one per line)
    files = [line.strip() for line in output.split("\n") if line.strip()]
    return files
