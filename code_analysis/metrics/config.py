"""
Configuration management for the metrics system.

This module handles loading, validating, and accessing the metrics
configuration from metricsConfig.json.
"""

import json
import logging
import os
from pathlib import Path
from typing import Dict, Optional

from code_analysis.metrics.models import MetricConfig, MetricsConfiguration

logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Loads and caches metrics configuration.

    This class provides centralized access to metrics configuration
    with validation and caching to avoid repeated I/O.

    Example:
        >>> loader = ConfigLoader()
        >>> config = loader.load()
        >>> metric_cfg = loader.get_metric_config("cyclomatic_complexity")
        >>> print(metric_cfg.max)
        10
    """

    _instance: Optional["ConfigLoader"] = None
    _config: Optional[MetricsConfiguration] = None
    _config_path: str

    def __new__(cls, config_path: Optional[str] = None) -> "ConfigLoader":
        """Singleton pattern to ensure single config instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config_path = config_path or "metricsConfig.json"
        return cls._instance

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration loader.

        Args:
            config_path: Path to metricsConfig.json (absolute or relative)
        """
        if config_path and config_path != self._config_path:
            self._config_path = config_path
            self._config = None  # Reset cache if path changes

    def _find_config_file(self) -> Optional[Path]:
        """
        Find the metrics configuration file.

        Searches multiple locations:
        1. Absolute path (if provided)
        2. Current working directory
        3. One level up
        4. Package directory

        Returns:
            Path to config file if found, None otherwise
        """
        if os.path.isabs(self._config_path):
            path = Path(self._config_path)
            if path.exists():
                return path
            return None

        # Try multiple locations
        potential_paths = [
            Path.cwd() / self._config_path,
            Path.cwd().parent / self._config_path,
            Path(__file__).parent.parent.parent / self._config_path,
        ]

        for path in potential_paths:
            if path.exists():
                logger.debug(f"Found metrics config at: {path}")
                return path

        logger.warning(
            f"Could not find metrics configuration file: {self._config_path}"
        )
        return None

    def load(self, force_reload: bool = False) -> MetricsConfiguration:
        """
        Load the metrics configuration.

        Args:
            force_reload: If True, reload even if cached

        Returns:
            MetricsConfiguration object with validated configuration

        Raises:
            FileNotFoundError: If config file cannot be found
            json.JSONDecodeError: If config file is not valid JSON
            ValueError: If configuration fails validation
        """
        if self._config is not None and not force_reload:
            return self._config

        config_path = self._find_config_file()
        if config_path is None:
            logger.warning("Using empty metrics configuration")
            self._config = MetricsConfiguration(metrics={}, weights={})
            return self._config

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Validate and parse using Pydantic
            self._config = MetricsConfiguration(**data)
            logger.info(
                f"Loaded {len(self._config.metrics)} metric configurations from {config_path}"
            )
            return self._config

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in metrics config: {e}", exc_info=True)
            raise
        except Exception as e:
            # Catching broad Exception here for logging before re-raising:
            # Config loading can fail for multiple reasons (FileNotFoundError, ValidationError, etc.)
            # Log with stack trace for debugging, then re-raise to let caller handle.
            logger.error(f"Failed to load metrics configuration: {e}", exc_info=True)
            raise

    def get_metric_config(self, metric_name: str) -> Optional[MetricConfig]:
        """
        Get configuration for a specific metric.

        Args:
            metric_name: Name of the metric

        Returns:
            MetricConfig if found, None otherwise
        """
        if self._config is None:
            self.load()

        return self._config.metrics.get(metric_name) if self._config else None

    def get_all_metrics(self) -> Dict[str, MetricConfig]:
        """
        Get all metric configurations.

        Returns:
            Dictionary of metric name -> MetricConfig
        """
        if self._config is None:
            self.load()

        return self._config.metrics if self._config else {}

    def get_metric_weight(self, metric_name: str) -> float:
        """
        Get the weight for a specific metric.

        Weights are used for calculating overall quality scores.

        Args:
            metric_name: Name of the metric

        Returns:
            Weight value, or 1.0 if not configured
        """
        if self._config is None:
            self.load()

        return self._config.weights.get(metric_name, 1.0) if self._config else 1.0

    def has_metric(self, metric_name: str) -> bool:
        """
        Check if a metric is configured.

        Args:
            metric_name: Name of the metric

        Returns:
            True if metric has configuration, False otherwise
        """
        if self._config is None:
            self.load()

        return (
            metric_name in self._config.metrics if self._config else False
        )

    def reset(self) -> None:
        """Reset cached configuration. Useful for testing."""
        self._config = None


# Global singleton instance
_config_loader = ConfigLoader()


def get_config_loader() -> ConfigLoader:
    """
    Get the global ConfigLoader instance.

    Returns:
        Singleton ConfigLoader instance
    """
    return _config_loader
