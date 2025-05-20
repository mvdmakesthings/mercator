"""
Mercator: A modular code analysis toolkit for AST-based repository analysis.

This package provides tools for analyzing code quality, dependency graphs,
and software metrics to help understand and improve codebases.
"""
import logging

from code_analysis.config import settings

# Configure logging based on settings
logging_level = getattr(logging, settings.LOG_LEVEL, logging.WARNING)
logging.basicConfig(
    level=logging_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Suppress verbose external library logs
logging.getLogger("tree_sitter").setLevel(logging.WARNING)
