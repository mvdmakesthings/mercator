"""Configuration management for code analysis."""
import json
import logging
import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Union


@dataclass
class AnalysisConfig:
    """
    Configuration for code analysis.

    This class uses the factory pattern for instantiation to avoid global mutable state.
    Use get_default_config() to retrieve the singleton instance, or create custom
    instances directly for testing or specialized use cases.
    """
    max_workers: int = field(default_factory=lambda: os.cpu_count() or 4)
    """
    Number of parallel workers for file analysis.

    Default: CPU count (or 4 if unable to detect).

    Rationale:
    - For I/O-bound tasks like AST parsing, you could use cpu_count * 2,
      but we use cpu_count as a conservative default to avoid resource exhaustion.
    - Users can override via constructor for specialized workloads.

    Tuning guide:
    - CPU-bound workloads: use cpu_count
    - I/O-bound workloads: use cpu_count * 2
    - Memory-constrained systems: use min(cpu_count, 4)
    - Network-bound workloads: use cpu_count * 4
    """

    chunk_size: int = 100
    """
    Number of files to process in each batch chunk.

    Default: 100 files per chunk.

    Rationale:
    - Balances memory usage with parallelism overhead
    - 100 files represents ~10-50MB in typical codebases
    - Small enough to provide frequent progress updates
    - Large enough to amortize thread pool dispatch costs

    Tuning guide:
    - Large repositories (>10k files): increase to 200-500
    - Small repositories (<1k files): decrease to 25-50
    - Memory-constrained: decrease to 25
    - Fast SSD with many cores: increase to 500
    """

    streaming_threshold: int = 1024 * 1024  # 1MB in bytes
    """
    File size threshold (in bytes) for switching to streaming mode.

    Default: 1MB (1,048,576 bytes).

    Rationale:
    - Files larger than 1MB are read in chunks to avoid memory spikes
    - Most source files are <100KB; 1MB catches outliers (generated code, bundled files)
    - Prevents OOM errors when analyzing repositories with large files

    Tuning guide:
    - High-memory systems (32GB+): increase to 5MB (5 * 1024 * 1024)
    - Low-memory systems (<8GB): decrease to 512KB (512 * 1024)
    - Analyzing minified/bundled JS: decrease to 256KB
    """

    use_streaming: bool = True
    detailed_output: bool = False
    language: Optional[str] = None
    output_dir: Optional[str] = None
    output_path: Optional[str] = None
    log_level: Union[str, int] = logging.WARNING
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_date_format: str = "%Y-%m-%d %H:%M:%S"
    metrics_config_path: str = "metricsConfig.json"
    skip_dependencies: bool = False

    # Source filtering options (ENABLED BY DEFAULT)
    source_only: bool = True
    """
    Enable source-only filtering (exclude tests, infrastructure, etc.).

    DEFAULT: True (enabled by default as of v2.0)
    Set to False or use --all-files flag to analyze everything.
    """

    source_filter_preset: str = 'balanced'
    """Preset mode for source filtering: 'strict', 'balanced', or 'permissive'"""

    source_config_path: Optional[str] = None
    """Path to .mercatorrc.json configuration file"""

    show_filters: bool = False
    """Show what would be filtered without actually filtering"""

    def __post_init__(self) -> None:
        """Validate configuration values."""
        if self.max_workers < 1:
            raise ValueError("max_workers must be at least 1")
        if self.chunk_size < 1:
            raise ValueError("chunk_size must be at least 1")
        if self.streaming_threshold < 0:
            raise ValueError("streaming_threshold cannot be negative")

        # Convert string log level to integer if needed
        if isinstance(self.log_level, str):
            # Convert to uppercase and look up numeric value
            level_name = self.log_level.upper()
            if not hasattr(logging, level_name):
                raise ValueError(f"Invalid log level: {self.log_level}")
            self.log_level = getattr(logging, level_name)

    def _find_schema_file(self) -> Optional[str]:
        """
        Find the metricsConfig.schema.json file.

        Returns:
            Path to schema file, or None if not found.
        """
        potential_paths = [
            "metricsConfig.schema.json",
            os.path.join("..", "metricsConfig.schema.json"),
            os.path.join(os.path.dirname(__file__), "..", "metricsConfig.schema.json"),
        ]
        for path in potential_paths:
            if os.path.exists(path):
                return path
        return None

    def load_metrics_config(self) -> Dict[str, Any]:
        """
        Load metrics configuration from the JSON file.

        Returns:
            Dictionary containing the metrics configuration.

        Note:
            The default location for the metrics config file is metricsConfig.json
            in the root directory of the project.
        """
        # First try the absolute path
        if os.path.isabs(self.metrics_config_path):
            config_path = self.metrics_config_path
        else:
            # Try multiple locations
            potential_paths = [
                # Current directory
                self.metrics_config_path,
                # One level up
                os.path.join("..", self.metrics_config_path),
                # Package directory
                os.path.join(os.path.dirname(__file__), "..", self.metrics_config_path),
            ]

            config_path = None
            for path in potential_paths:
                if os.path.exists(path):
                    config_path = path
                    break

        if not config_path or not os.path.exists(config_path):
            logging.warning("Could not find metrics configuration file: %s", self.metrics_config_path)
            return {"metrics": {}}  # Return empty metrics config

        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Attempt schema validation if jsonschema is available
            try:
                import jsonschema
                schema_path = self._find_schema_file()
                if schema_path and os.path.exists(schema_path):
                    with open(schema_path, "r") as schema_file:
                        schema = json.load(schema_file)
                    jsonschema.validate(config_data, schema)
                    logging.debug("Metrics configuration validated against schema")
            except ImportError:
                logging.debug("jsonschema not available, skipping validation")
            except FileNotFoundError:
                # JUSTIFICATION: Schema file is optional for validation.
                # If not found, skip validation and continue (graceful degradation).
                logging.debug("Schema file not found, skipping validation")
            except Exception as e:
                # JUSTIFICATION: jsonschema.ValidationError cannot be imported at top level
                # because jsonschema is an optional dependency (not always installed).
                # Check dynamically and wrap in ConfigurationError for better error messages.
                if e.__class__.__module__ == 'jsonschema.exceptions' and e.__class__.__name__ == 'ValidationError':
                    from code_analysis.exceptions import ConfigurationError
                    raise ConfigurationError(f"Invalid metrics configuration: {str(e)}") from e
                else:
                    # Re-raise other unexpected exceptions (no silent failures)
                    raise

            return config_data  # type: ignore[no-any-return]
        except (json.JSONDecodeError, OSError) as e:
            logging.warning("Could not load metrics configuration: %s", e)
            return {"metrics": {}}


class _ConfigManager:
    """
    Manages the singleton AnalysisConfig instance.

    This class-based singleton eliminates the need for global statements
    while maintaining the same singleton pattern behavior.
    """

    _instance: Optional[AnalysisConfig] = None

    @classmethod
    def get_instance(cls) -> AnalysisConfig:
        """
        Get or create the singleton config instance.

        Returns:
            The default AnalysisConfig singleton instance.
        """
        if cls._instance is None:
            cls._instance = AnalysisConfig()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """
        Reset the singleton instance.

        Warning:
            This should only be used in test fixtures to ensure test isolation.
        """
        cls._instance = None


def get_default_config() -> AnalysisConfig:
    """
    Factory for default configuration. Creates singleton on first call.

    This function implements the factory pattern to avoid global mutable state.
    The singleton is lazily initialized on first access.

    Returns:
        The default AnalysisConfig singleton instance.

    Example:
        >>> config = get_default_config()
        >>> config.max_workers = 8  # Modifies singleton
        >>> config2 = get_default_config()
        >>> assert config2.max_workers == 8  # Same instance

    Note:
        For testing, use reset_default_config() to clear the singleton
        between tests to ensure test isolation.
    """
    return _ConfigManager.get_instance()


def reset_default_config() -> None:
    """
    Reset default config. Primarily for testing.

    This function clears the singleton instance, forcing the next call to
    get_default_config() to create a fresh instance with default values.

    Warning:
        This should only be used in test fixtures to ensure test isolation.
        Using this in production code can lead to unexpected behavior.

    Example:
        >>> # In a pytest fixture
        >>> @pytest.fixture(autouse=True)
        >>> def reset_config():
        >>>     reset_default_config()
        >>>     yield
        >>>     reset_default_config()
    """
    _ConfigManager.reset_instance()
