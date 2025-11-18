"""
Logging Utilities
----------------
Provides consistent logging setup and helper functions for the code analysis toolkit.
"""
import logging
import sys
from typing import Optional, Union

from code_analysis.config import get_default_config

# Define log levels dictionary for easy reference
LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def configure_root_logger() -> None:
    """
    Configure the root logger based on default configuration.
    This should be called once at application startup.
    """
    config = get_default_config()
    logging.basicConfig(
        level=config.log_level,
        format=config.log_format,
        datefmt=config.log_date_format,
    )

    # Suppress verbose external library logs
    logging.getLogger("tree_sitter").setLevel(logging.WARNING)


def get_logger(name: str, level: Optional[Union[str, int]] = None) -> logging.Logger:
    """
    Get a logger with the specified name and level.

    Args:
        name: Logger name (typically __name__ from the calling module)
        level: Optional log level override (string or int)

    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)

    if level is not None:
        if isinstance(level, str) and level.upper() in LOG_LEVELS:
            logger.setLevel(LOG_LEVELS[level.upper()])
        elif isinstance(level, int):
            logger.setLevel(level)

    return logger


def get_cli_logger() -> logging.Logger:
    """
    Get a special logger for CLI output that always shows
    messages regardless of the global log level.

    Returns:
        Logger configured for CLI output
    """
    cli_logger = logging.getLogger("cli_output")

    # Check if handlers are already configured to avoid duplicates
    if not cli_logger.handlers:
        # Always show CLI output regardless of root logger level
        cli_handler = logging.StreamHandler(sys.stdout)
        cli_handler.setLevel(logging.INFO)
        cli_formatter = logging.Formatter("%(message)s")
        cli_handler.setFormatter(cli_formatter)
        cli_logger.addHandler(cli_handler)
        cli_logger.setLevel(logging.INFO)
        cli_logger.propagate = False  # Don't propagate to root logger

    return cli_logger


def configure_file_logger(
    logger_name: str,
    file_path: str,
    level: Union[str, int] = logging.DEBUG,
    format_str: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
) -> logging.Logger:
    """
    Configure a logger to write to a file.

    Args:
        logger_name: Name of the logger
        file_path: Path to the log file
        level: Log level (string or int)
        format_str: Log message format string

    Returns:
        Configured logger
    """
    logger = logging.getLogger(logger_name)

    # Check if handlers are already configured to avoid duplicates
    if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        file_handler = logging.FileHandler(file_path)

        if isinstance(level, str) and level.upper() in LOG_LEVELS:
            file_handler.setLevel(LOG_LEVELS[level.upper()])
        else:
            file_handler.setLevel(level)

        formatter = logging.Formatter(format_str)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
