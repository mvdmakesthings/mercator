"""
Tests for configuration management module.

This module tests error handling, validation, and edge cases
in the configuration system.
"""

import json
import logging
import tempfile
from pathlib import Path

import pytest

from code_analysis.config import AnalysisConfig


class TestAnalysisConfig:
    """Test suite for AnalysisConfig."""

    def test_config_invalid_log_level(self):
        """Test configuration with invalid log level string."""
        with pytest.raises(ValueError, match="Invalid log level"):
            AnalysisConfig(log_level="INVALID_LEVEL")

    def test_config_valid_log_level_conversion(self):
        """Test that valid log level strings are converted to integers."""
        config = AnalysisConfig(log_level="DEBUG")
        assert config.log_level == logging.DEBUG

        config = AnalysisConfig(log_level="INFO")
        assert config.log_level == logging.INFO

        config = AnalysisConfig(log_level="WARNING")
        assert config.log_level == logging.WARNING

        config = AnalysisConfig(log_level="ERROR")
        assert config.log_level == logging.ERROR

        config = AnalysisConfig(log_level="CRITICAL")
        assert config.log_level == logging.CRITICAL

    def test_config_log_level_case_insensitive(self):
        """Test that log level strings are case-insensitive."""
        config = AnalysisConfig(log_level="debug")
        assert config.log_level == logging.DEBUG

        config = AnalysisConfig(log_level="WaRnInG")
        assert config.log_level == logging.WARNING

    def test_config_log_level_already_int(self):
        """Test that integer log levels are preserved."""
        config = AnalysisConfig(log_level=logging.DEBUG)
        assert config.log_level == logging.DEBUG

    def test_config_invalid_max_workers(self):
        """Test validation of max_workers parameter."""
        with pytest.raises(ValueError, match="max_workers must be at least 1"):
            AnalysisConfig(max_workers=0)

        with pytest.raises(ValueError, match="max_workers must be at least 1"):
            AnalysisConfig(max_workers=-1)

    def test_config_invalid_chunk_size(self):
        """Test validation of chunk_size parameter."""
        with pytest.raises(ValueError, match="chunk_size must be at least 1"):
            AnalysisConfig(chunk_size=0)

        with pytest.raises(ValueError, match="chunk_size must be at least 1"):
            AnalysisConfig(chunk_size=-5)

    def test_config_invalid_streaming_threshold(self):
        """Test validation of streaming_threshold parameter."""
        with pytest.raises(ValueError, match="streaming_threshold cannot be negative"):
            AnalysisConfig(streaming_threshold=-1)

        with pytest.raises(ValueError, match="streaming_threshold cannot be negative"):
            AnalysisConfig(streaming_threshold=-1000)

        # Zero should be allowed
        config = AnalysisConfig(streaming_threshold=0)
        assert config.streaming_threshold == 0

    def test_load_metrics_config_missing_file(self):
        """Test loading metrics config when file doesn't exist."""
        config = AnalysisConfig(metrics_config_path="/nonexistent/path/config.json")
        result = config.load_metrics_config()

        # Should return empty metrics config
        assert result == {"metrics": {}}

    def test_load_metrics_config_invalid_json(self):
        """Test loading metrics config with malformed JSON."""
        # Create temporary file with invalid JSON
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json content }")
            temp_path = f.name

        try:
            config = AnalysisConfig(metrics_config_path=temp_path)
            result = config.load_metrics_config()

            # Should return empty metrics config on JSON error
            assert result == {"metrics": {}}
        finally:
            # Clean up
            Path(temp_path).unlink()

    def test_load_metrics_config_valid_file(self):
        """Test loading valid metrics config file."""
        # Create temporary file with valid JSON
        test_config = {
            "metrics": {
                "loc": {
                    "min": 0,
                    "max": 1000,
                    "type": "total"
                }
            }
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_config, f)
            temp_path = f.name

        try:
            config = AnalysisConfig(metrics_config_path=temp_path)
            result = config.load_metrics_config()

            assert result == test_config
            assert "metrics" in result
            assert "loc" in result["metrics"]
        finally:
            # Clean up
            Path(temp_path).unlink()

    def test_load_metrics_config_absolute_path(self):
        """Test loading metrics config with absolute path."""
        # Create temporary file with valid JSON
        test_config = {"metrics": {}}

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_config, f)
            temp_path = f.name

        try:
            # Use absolute path
            config = AnalysisConfig(metrics_config_path=temp_path)
            result = config.load_metrics_config()

            assert result == test_config
        finally:
            # Clean up
            Path(temp_path).unlink()

    def test_load_metrics_config_file_read_error(self):
        """Test loading metrics config when file read fails."""
        # Create a directory with the name of the config file to cause OSError
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            config_path.mkdir()  # Create directory instead of file

            config = AnalysisConfig(metrics_config_path=str(config_path))
            result = config.load_metrics_config()

            # Should return empty metrics config on OSError
            assert result == {"metrics": {}}

    def test_config_defaults(self):
        """Test that default configuration values are set correctly."""
        config = AnalysisConfig()

        assert config.max_workers == 4
        assert config.chunk_size == 100
        assert config.streaming_threshold == 1024 * 1024
        assert config.use_streaming is True
        assert config.detailed_output is False
        assert config.language is None
        assert config.output_dir is None
        assert config.output_path is None
        assert config.log_level == logging.WARNING
        assert config.metrics_config_path == "metricsConfig.json"
