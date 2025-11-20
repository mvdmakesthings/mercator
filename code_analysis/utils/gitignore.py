import os
from typing import List

def parse_gitignore(gitignore_path: str) -> List[str]:
    """
    Parse a .gitignore file and return a list of ignore patterns.

    Args:
        gitignore_path: Path to the .gitignore file

    Returns:
        List of ignore patterns (one per line, excluding comments and empty lines)
    """
    patterns: List[str] = []
    if not os.path.exists(gitignore_path):
        return patterns
    with open(gitignore_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            patterns.append(line)
    return patterns

def is_ignored(filepath: str, ignore_patterns: List[str], root_dir: str) -> bool:
    """
    Check if a file should be ignored based on .gitignore patterns and default rules.

    Also ignores files in any 'tests' directory by default.

    Args:
        filepath: Absolute or relative path to the file
        ignore_patterns: List of gitignore-style patterns
        root_dir: Root directory for relative path calculation

    Returns:
        True if the file should be ignored, False otherwise
    """
    import fnmatch
    rel_path = os.path.relpath(filepath, root_dir)
    # Ignore files in any 'tests' directory by default
    parts = rel_path.split(os.sep)
    if "tests" in parts:
        return True
    for pattern in ignore_patterns:
        if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(filepath, pattern):
            return True
        if pattern.endswith("/") and rel_path.startswith(pattern.rstrip("/")):
            return True
    return False
