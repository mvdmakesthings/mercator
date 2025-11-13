"""
Mercator: A modular code analysis toolkit for AST-based repository analysis.

This package provides tools for analyzing code quality, dependency graphs,
and software metrics to help understand and improve codebases.
"""
import sys

# Enforce Python version requirement
REQUIRED_PYTHON_VERSION = (3, 11, 8)

if sys.version_info < REQUIRED_PYTHON_VERSION:
    version_str = ".".join(map(str, REQUIRED_PYTHON_VERSION))
    current_str = ".".join(map(str, sys.version_info[:3]))
    raise RuntimeError(
        f"Mercator requires Python {version_str} or higher. "
        f"You are using Python {current_str}. "
        f"Please upgrade your Python version or use a virtual environment with Python {version_str}+."
    )

from code_analysis.utils.logging_utils import configure_root_logger

# Configure logging when the package is imported
configure_root_logger()
