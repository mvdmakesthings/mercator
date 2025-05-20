"""Configuration management for code analysis."""
import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Union


@dataclass
class AnalysisConfig:
    """Configuration for code analysis."""
    max_workers: int = 4
    chunk_size: int = 100
    streaming_threshold: int = 1024 * 1024  # 1MB
    use_streaming: bool = True
    detailed_output: bool = False
    language: Optional[str] = None
    output_dir: Optional[str] = None
    output_path: Optional[str] = None
    log_level: Union[str, int] = logging.WARNING
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_date_format: str = "%Y-%m-%d %H:%M:%S"
    metrics_config_path: str = "metricsConfig.json"

    def __post_init__(self):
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
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logging.warning("Could not load metrics configuration: %s", e)
            return {"metrics": {}}


# Global config instance with default values
settings = AnalysisConfig()