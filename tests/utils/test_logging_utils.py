"""
Tests for logging_utils module
-------------------------------
Comprehensive test coverage for all logging utility functions.
"""
import logging
import sys
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch, call

import pytest

from code_analysis.utils.logging_utils import (
    LOG_LEVELS,
    configure_file_logger,
    configure_root_logger,
    get_cli_logger,
    get_logger,
)


class TestConfigureRootLogger:
    """Tests for configure_root_logger function."""

    @patch("code_analysis.utils.logging_utils.get_default_config")
    @patch("code_analysis.utils.logging_utils.logging.basicConfig")
    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_configure_root_logger_default_config(
        self, mock_get_logger, mock_basic_config, mock_get_config
    ):
        """Test configure_root_logger uses default config."""
        # Setup mock config
        mock_config = Mock()
        mock_config.log_level = logging.INFO
        mock_config.log_format = "%(levelname)s - %(message)s"
        mock_config.log_date_format = "%Y-%m-%d %H:%M:%S"
        mock_get_config.return_value = mock_config

        # Setup tree_sitter logger mock
        mock_ts_logger = Mock()
        mock_get_logger.return_value = mock_ts_logger

        # Execute
        configure_root_logger()

        # Verify basicConfig called with correct parameters
        mock_basic_config.assert_called_once_with(
            level=logging.INFO,
            format="%(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Verify tree_sitter logger level set
        mock_get_logger.assert_called_once_with("tree_sitter")
        mock_ts_logger.setLevel.assert_called_once_with(logging.WARNING)

    @patch("code_analysis.utils.logging_utils.get_default_config")
    @patch("code_analysis.utils.logging_utils.logging.basicConfig")
    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_configure_root_logger_debug_level(
        self, mock_get_logger, mock_basic_config, mock_get_config
    ):
        """Test configure_root_logger with DEBUG level."""
        # Setup mock config with DEBUG level
        mock_config = Mock()
        mock_config.log_level = logging.DEBUG
        mock_config.log_format = "%(message)s"
        mock_config.log_date_format = "%H:%M:%S"
        mock_get_config.return_value = mock_config

        mock_ts_logger = Mock()
        mock_get_logger.return_value = mock_ts_logger

        # Execute
        configure_root_logger()

        # Verify DEBUG level passed to basicConfig
        mock_basic_config.assert_called_once_with(
            level=logging.DEBUG,
            format="%(message)s",
            datefmt="%H:%M:%S",
        )


class TestGetLogger:
    """Tests for get_logger function."""

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_no_level(self, mock_get_logger):
        """Test get_logger with no level override."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module")

        # Verify
        mock_get_logger.assert_called_once_with("test_module")
        mock_logger.setLevel.assert_not_called()
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_string_level_upper(self, mock_get_logger):
        """Test get_logger with uppercase string level."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module", "DEBUG")

        # Verify
        mock_logger.setLevel.assert_called_once_with(logging.DEBUG)
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_string_level_lower(self, mock_get_logger):
        """Test get_logger with lowercase string level."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module", "info")

        # Verify
        mock_logger.setLevel.assert_called_once_with(logging.INFO)
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_string_level_mixed_case(self, mock_get_logger):
        """Test get_logger with mixed case string level."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module", "WaRnInG")

        # Verify
        mock_logger.setLevel.assert_called_once_with(logging.WARNING)
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_int_level(self, mock_get_logger):
        """Test get_logger with integer level."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module", 10)  # DEBUG = 10

        # Verify
        mock_logger.setLevel.assert_called_once_with(10)
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_invalid_string_level(self, mock_get_logger):
        """Test get_logger with invalid string level (should not set level)."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_logger("test_module", "INVALID")

        # Verify - should not call setLevel for invalid string
        mock_logger.setLevel.assert_not_called()
        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_logger_all_standard_levels(self, mock_get_logger):
        """Test get_logger with all standard log levels."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Test each level
        for level_name, level_value in LOG_LEVELS.items():
            mock_logger.reset_mock()
            get_logger("test_module", level_name)
            mock_logger.setLevel.assert_called_once_with(level_value)


class TestGetCliLogger:
    """Tests for get_cli_logger function."""

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.StreamHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_get_cli_logger_first_call(
        self, mock_formatter_class, mock_stream_handler_class, mock_get_logger
    ):
        """Test get_cli_logger creates handler on first call."""
        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []  # No handlers yet
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_stream_handler_class.return_value = mock_handler

        mock_formatter = Mock()
        mock_formatter_class.return_value = mock_formatter

        # Execute
        result = get_cli_logger()

        # Verify logger retrieved
        mock_get_logger.assert_called_once_with("cli_output")

        # Verify StreamHandler created with stdout
        mock_stream_handler_class.assert_called_once_with(sys.stdout)

        # Verify handler configured
        mock_handler.setLevel.assert_called_once_with(logging.INFO)
        mock_formatter_class.assert_called_once_with("%(message)s")
        mock_handler.setFormatter.assert_called_once_with(mock_formatter)

        # Verify handler added to logger
        mock_logger.addHandler.assert_called_once_with(mock_handler)
        mock_logger.setLevel.assert_called_once_with(logging.INFO)
        assert mock_logger.propagate is False

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_get_cli_logger_subsequent_call(self, mock_get_logger):
        """Test get_cli_logger skips handler creation on subsequent calls."""
        # Setup mock with existing handler
        mock_logger = Mock()
        mock_handler = Mock()
        mock_logger.handlers = [mock_handler]  # Already has handler
        mock_get_logger.return_value = mock_logger

        # Execute
        result = get_cli_logger()

        # Verify logger retrieved but no new handler added
        mock_get_logger.assert_called_once_with("cli_output")
        mock_logger.addHandler.assert_not_called()

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.StreamHandler")
    def test_get_cli_logger_handler_deduplication(
        self, mock_stream_handler_class, mock_get_logger
    ):
        """Test get_cli_logger properly deduplicates handlers."""
        # First call - no handlers
        mock_logger_empty = Mock()
        mock_logger_empty.handlers = []

        # Second call - has handlers
        mock_logger_with_handlers = Mock()
        mock_logger_with_handlers.handlers = [Mock()]

        mock_get_logger.side_effect = [mock_logger_empty, mock_logger_with_handlers]
        mock_stream_handler_class.return_value = Mock()

        # First call - should create handler
        get_cli_logger()
        assert mock_logger_empty.addHandler.called

        # Second call - should not create handler
        get_cli_logger()
        assert not mock_logger_with_handlers.addHandler.called


class TestConfigureFileLogger:
    """Tests for configure_file_logger function."""

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.FileHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_configure_file_logger_default_params(
        self, mock_formatter_class, mock_file_handler_class, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger with default parameters."""
        log_file = tmp_path / "test.log"

        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_file_handler_class.return_value = mock_handler

        mock_formatter = Mock()
        mock_formatter_class.return_value = mock_formatter

        # Execute
        result = configure_file_logger("test_logger", str(log_file))

        # Verify logger retrieved
        mock_get_logger.assert_called_once_with("test_logger")

        # Verify FileHandler created
        mock_file_handler_class.assert_called_once_with(str(log_file))

        # Verify handler configured with defaults
        mock_handler.setLevel.assert_called_once_with(logging.DEBUG)
        mock_formatter_class.assert_called_once_with(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        mock_handler.setFormatter.assert_called_once_with(mock_formatter)

        # Verify handler added
        mock_logger.addHandler.assert_called_once_with(mock_handler)

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.FileHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_configure_file_logger_string_level(
        self, mock_formatter_class, mock_file_handler_class, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger with string log level."""
        log_file = tmp_path / "test.log"

        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_file_handler_class.return_value = mock_handler

        mock_formatter = Mock()
        mock_formatter_class.return_value = mock_formatter

        # Execute with INFO level
        result = configure_file_logger("test_logger", str(log_file), level="INFO")

        # Verify handler level set correctly
        mock_handler.setLevel.assert_called_once_with(logging.INFO)

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.FileHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_configure_file_logger_int_level(
        self, mock_formatter_class, mock_file_handler_class, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger with integer log level."""
        log_file = tmp_path / "test.log"

        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_file_handler_class.return_value = mock_handler

        mock_formatter_class.return_value = Mock()

        # Execute with int level
        result = configure_file_logger("test_logger", str(log_file), level=30)

        # Verify handler level set correctly
        mock_handler.setLevel.assert_called_once_with(30)

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.FileHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_configure_file_logger_custom_format(
        self, mock_formatter_class, mock_file_handler_class, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger with custom format string."""
        log_file = tmp_path / "test.log"

        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_file_handler_class.return_value = mock_handler

        mock_formatter = Mock()
        mock_formatter_class.return_value = mock_formatter

        # Execute with custom format
        custom_format = "%(levelname)s: %(message)s"
        result = configure_file_logger(
            "test_logger", str(log_file), format_str=custom_format
        )

        # Verify formatter created with custom format
        mock_formatter_class.assert_called_once_with(custom_format)

        assert result == mock_logger

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    def test_configure_file_logger_handler_deduplication(
        self, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger avoids duplicate file handlers."""
        log_file = tmp_path / "test.log"

        # Setup mock logger with existing FileHandler (real instance)
        mock_logger = logging.getLogger("test_dedup")
        # Clear any existing handlers
        mock_logger.handlers = []
        # Add a real FileHandler
        real_file_handler = logging.FileHandler(str(log_file))
        mock_logger.addHandler(real_file_handler)

        mock_get_logger.return_value = mock_logger

        initial_handler_count = len(mock_logger.handlers)

        # Execute
        result = configure_file_logger("test_logger", str(log_file))

        # Verify no new handler added (count stays the same)
        assert len(result.handlers) == initial_handler_count
        assert result == mock_logger

        # Cleanup
        real_file_handler.close()

    def test_configure_file_logger_allows_non_file_handlers(self, tmp_path):
        """Test configure_file_logger adds handler when only non-file handlers exist."""
        log_file = tmp_path / "test.log"

        # Create a fresh logger for this test
        test_logger_name = "test_non_file_unique"
        test_logger = logging.getLogger(test_logger_name)
        # Clear any existing handlers
        test_logger.handlers = []
        # Add a StreamHandler (not a FileHandler)
        stream_handler = logging.StreamHandler(sys.stdout)
        test_logger.addHandler(stream_handler)

        initial_handler_count = len(test_logger.handlers)

        # Execute
        result = configure_file_logger(test_logger_name, str(log_file))

        # Verify handler was added (count increases by 1)
        assert len(result.handlers) == initial_handler_count + 1
        # Verify at least one FileHandler exists now
        assert any(isinstance(h, logging.FileHandler) for h in result.handlers)

        # Cleanup
        for handler in result.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.close()
        test_logger.handlers = []

    @patch("code_analysis.utils.logging_utils.logging.getLogger")
    @patch("code_analysis.utils.logging_utils.logging.FileHandler")
    @patch("code_analysis.utils.logging_utils.logging.Formatter")
    def test_configure_file_logger_all_parameters(
        self, mock_formatter_class, mock_file_handler_class, mock_get_logger, tmp_path
    ):
        """Test configure_file_logger with all parameters specified."""
        log_file = tmp_path / "custom.log"

        # Setup mocks
        mock_logger = Mock()
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        mock_handler = Mock()
        mock_file_handler_class.return_value = mock_handler

        mock_formatter = Mock()
        mock_formatter_class.return_value = mock_formatter

        # Execute with all parameters
        custom_format = "%(name)s - %(levelname)s - %(message)s"
        result = configure_file_logger(
            logger_name="custom_logger",
            file_path=str(log_file),
            level="ERROR",
            format_str=custom_format,
        )

        # Verify all parameters used correctly
        mock_get_logger.assert_called_once_with("custom_logger")
        mock_file_handler_class.assert_called_once_with(str(log_file))
        mock_handler.setLevel.assert_called_once_with(logging.ERROR)
        mock_formatter_class.assert_called_once_with(custom_format)

        assert result == mock_logger


class TestLogLevelsConstant:
    """Tests for LOG_LEVELS constant."""

    def test_log_levels_contains_all_standard_levels(self):
        """Test LOG_LEVELS dictionary contains all standard log levels."""
        assert "DEBUG" in LOG_LEVELS
        assert "INFO" in LOG_LEVELS
        assert "WARNING" in LOG_LEVELS
        assert "ERROR" in LOG_LEVELS
        assert "CRITICAL" in LOG_LEVELS

    def test_log_levels_values_are_correct(self):
        """Test LOG_LEVELS values match logging module constants."""
        assert LOG_LEVELS["DEBUG"] == logging.DEBUG
        assert LOG_LEVELS["INFO"] == logging.INFO
        assert LOG_LEVELS["WARNING"] == logging.WARNING
        assert LOG_LEVELS["ERROR"] == logging.ERROR
        assert LOG_LEVELS["CRITICAL"] == logging.CRITICAL

    def test_log_levels_count(self):
        """Test LOG_LEVELS has exactly 5 entries."""
        assert len(LOG_LEVELS) == 5
