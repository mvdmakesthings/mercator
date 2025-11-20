"""
Tests for configuration management module.

This module tests error handling, validation, and edge cases
in the configuration system.
"""

import json
import logging
import os
import tempfile
from pathlib import Path

import pytest

from code_analysis.config import (
    AnalysisConfig,
    get_default_config,
    reset_default_config,
)
from code_analysis.exceptions import ConfigurationError


class TestAnalysisConfig:
    """Test suite for AnalysisConfig."""

    @pytest.fixture(autouse=True)
    def reset_config(self):
        """Reset default config before and after each test for isolation."""
        reset_default_config()
        yield
        reset_default_config()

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

        # max_workers should be CPU count or 4
        expected_workers = os.cpu_count() or 4
        assert config.max_workers == expected_workers
        assert config.chunk_size == 100
        assert config.streaming_threshold == 1024 * 1024
        assert config.use_streaming is True
        assert config.detailed_output is False
        assert config.language is None
        assert config.output_dir is None
        assert config.output_path is None
        assert config.log_level == logging.WARNING
        assert config.metrics_config_path == "metricsConfig.json"

    def test_factory_pattern(self):
        """Test that factory pattern creates singleton instance."""
        config1 = get_default_config()
        config2 = get_default_config()

        # Should be the same instance
        assert config1 is config2

    def test_factory_pattern_persists_changes(self):
        """Test that changes to singleton persist across calls."""
        config1 = get_default_config()
        config1.language = "python"
        config1.chunk_size = 200

        config2 = get_default_config()
        assert config2.language == "python"
        assert config2.chunk_size == 200

    def test_reset_default_config(self):
        """Test that reset_default_config creates fresh instance."""
        config1 = get_default_config()
        config1.language = "python"
        config1.chunk_size = 200

        reset_default_config()

        config2 = get_default_config()
        # Should be a new instance with defaults
        assert config2 is not config1
        assert config2.language is None
        assert config2.chunk_size == 100

    def test_max_workers_uses_cpu_count(self):
        """Test that max_workers defaults to CPU count."""
        config = AnalysisConfig()
        expected_workers = os.cpu_count() or 4
        assert config.max_workers == expected_workers

    def test_max_workers_override(self):
        """Test that max_workers can be overridden."""
        config = AnalysisConfig(max_workers=8)
        assert config.max_workers == 8


class TestSchemaValidation:
    """Test JSON schema validation of metrics configuration."""

    @pytest.fixture(autouse=True)
    def reset_config(self):
        """Reset default config before and after each test for isolation."""
        reset_default_config()
        yield
        reset_default_config()

    @pytest.fixture
    def valid_metrics_config(self):
        """Return a valid metrics configuration."""
        return {
            "metrics": {
                "avg_cyclomatic_complexity": {
                    "min": 1,
                    "max": 10,
                    "type": "average",
                    "severity": {"warning": 10, "high": 20, "critical": 50},
                    "description": "Average cyclomatic complexity",
                },
                "comment_density": {
                    "min": 20,
                    "max": 40,
                    "type": "percentage",
                    "severity": {"warning": [15, 45], "high": [10, 50], "critical": [0, 60]},
                    "description": "Comment density percentage",
                },
                "maintainability_index": {
                    "min": 85,
                    "max": 100,
                    "type": "average",
                    "severity": {"warning": 65, "high": 50, "critical": 20},
                    "higherIsBetter": True,
                    "description": "Maintainability index",
                },
            },
            "weights": {
                "avg_cyclomatic_complexity": 10,
                "comment_density": 5,
                "maintainability_index": 10,
            },
        }

    @pytest.fixture
    def valid_schema(self):
        """Load the actual JSON schema."""
        schema_path = Path(__file__).parent.parent.parent / "metricsConfig.schema.json"
        with open(schema_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_valid_config_passes_validation(self, valid_metrics_config):
        """Test that valid configuration passes schema validation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create schema file
            schema_path = Path(temp_dir) / "metricsConfig.schema.json"
            actual_schema_path = Path(__file__).parent.parent.parent / "metricsConfig.schema.json"
            with open(actual_schema_path, "r", encoding="utf-8") as f:
                schema = json.load(f)
            with open(schema_path, "w", encoding="utf-8") as f:
                json.dump(schema, f)

            # Create config file
            config_path = Path(temp_dir) / "metricsConfig.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(valid_metrics_config, f)

            # Change to temp directory so schema is found
            original_dir = os.getcwd()
            try:
                os.chdir(temp_dir)
                config = AnalysisConfig(metrics_config_path="metricsConfig.json")
                loaded_config = config.load_metrics_config()
                assert "metrics" in loaded_config
            finally:
                os.chdir(original_dir)

    def test_missing_required_field_raises_error(self):
        """Test schema validation catches missing required fields."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create schema
            schema_path = Path(temp_dir) / "metricsConfig.schema.json"
            actual_schema_path = Path(__file__).parent.parent.parent / "metricsConfig.schema.json"
            with open(actual_schema_path, "r", encoding="utf-8") as f:
                schema = json.load(f)
            with open(schema_path, "w", encoding="utf-8") as f:
                json.dump(schema, f)

            # Invalid config - missing required "metrics" field
            invalid_config = {"weights": {"some_metric": 10}}
            config_path = Path(temp_dir) / "metricsConfig.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(invalid_config, f)

            original_dir = os.getcwd()
            try:
                os.chdir(temp_dir)
                config = AnalysisConfig(metrics_config_path="metricsConfig.json")
                with pytest.raises(ConfigurationError, match="Invalid metrics configuration"):
                    config.load_metrics_config()
            finally:
                os.chdir(original_dir)

    def test_invalid_metric_type_raises_error(self, valid_metrics_config):
        """Test schema validation catches invalid metric type."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create schema
            schema_path = Path(temp_dir) / "metricsConfig.schema.json"
            actual_schema_path = Path(__file__).parent.parent.parent / "metricsConfig.schema.json"
            with open(actual_schema_path, "r", encoding="utf-8") as f:
                schema = json.load(f)
            with open(schema_path, "w", encoding="utf-8") as f:
                json.dump(schema, f)

            # Invalid config - wrong metric type
            invalid_config = valid_metrics_config.copy()
            invalid_config["metrics"]["avg_cyclomatic_complexity"]["type"] = "invalid_type"
            config_path = Path(temp_dir) / "metricsConfig.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(invalid_config, f)

            original_dir = os.getcwd()
            try:
                os.chdir(temp_dir)
                config = AnalysisConfig(metrics_config_path="metricsConfig.json")
                with pytest.raises(ConfigurationError, match="Invalid metrics configuration"):
                    config.load_metrics_config()
            finally:
                os.chdir(original_dir)

    def test_schema_validation_graceful_fallback(self, valid_metrics_config):
        """Test that missing schema file doesn't break loading."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create config but no schema
            config_path = Path(temp_dir) / "metricsConfig.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(valid_metrics_config, f)

            original_dir = os.getcwd()
            try:
                os.chdir(temp_dir)
                config = AnalysisConfig(metrics_config_path="metricsConfig.json")
                loaded_config = config.load_metrics_config()
                # Should load successfully without schema validation
                assert "metrics" in loaded_config
            finally:
                os.chdir(original_dir)


class TestExampleConfigurations:
    """Test that example configurations are valid."""

    @pytest.fixture
    def valid_schema(self):
        """Load the actual JSON schema."""
        schema_path = Path(__file__).parent.parent.parent / "metricsConfig.schema.json"
        with open(schema_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_strict_config_is_valid(self, valid_schema):
        """Test that strict example config is valid."""
        strict_path = Path(__file__).parent.parent.parent / "examples" / "metricsConfig.strict.json"
        with open(strict_path, "r", encoding="utf-8") as f:
            strict_config = json.load(f)

        # Should not raise validation error
        try:
            import jsonschema

            jsonschema.validate(strict_config, valid_schema)
        except ImportError:
            pytest.skip("jsonschema not available")

    def test_relaxed_config_is_valid(self, valid_schema):
        """Test that relaxed example config is valid."""
        relaxed_path = Path(__file__).parent.parent.parent / "examples" / "metricsConfig.relaxed.json"
        with open(relaxed_path, "r", encoding="utf-8") as f:
            relaxed_config = json.load(f)

        # Should not raise validation error
        try:
            import jsonschema

            jsonschema.validate(relaxed_config, valid_schema)
        except ImportError:
            pytest.skip("jsonschema not available")

    def test_main_config_is_valid(self, valid_schema):
        """Test that main metricsConfig.json is valid."""
        main_path = Path(__file__).parent.parent.parent / "metricsConfig.json"
        with open(main_path, "r", encoding="utf-8") as f:
            main_config = json.load(f)

        # Should not raise validation error
        try:
            import jsonschema

            jsonschema.validate(main_config, valid_schema)
        except ImportError:
            pytest.skip("jsonschema not available")
