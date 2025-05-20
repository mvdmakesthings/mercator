"""
Environment variable-based configuration using os.environ.
"""
import json
import os
from typing import Any, Dict


def get_env(key: str, default: Any, cast_type: Any = str) -> Any:
    """
    Get an environment variable and cast it to the given type.
    
    Args:
        key: Environment variable name
        default: Default value if environment variable is not set
        cast_type: Type to cast the value to
        
    Returns:
        The environment variable value cast to the specified type, or the default value
    """
    value = os.environ.get(key, default)
    try:
        return cast_type(value)
    except Exception:  # pylint: disable=broad-except
        return default


class Settings:
    """
    Configuration settings for the code analysis toolkit, loaded from environment variables.
    
    Attributes:
        ANALYSIS_OUTPUT_DIR: Directory where analysis results are stored
        MAX_WORKERS: Maximum number of parallel workers for analysis
        LOG_LEVEL: Default logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        CACHE_ANALYSIS: Whether to cache analysis results
        METRICS_CONFIG_PATH: Path to the metrics configuration file
    """

    ANALYSIS_OUTPUT_DIR = get_env("ANALYSIS_OUTPUT_DIR", "analysis_results")
    MAX_WORKERS = get_env("MAX_WORKERS", 4, int)
    LOG_LEVEL = get_env("LOG_LEVEL", "WARNING")
    CACHE_ANALYSIS = get_env("CACHE_ANALYSIS", "True").lower() in ("true", "1", "yes")
    METRICS_CONFIG_PATH = get_env(
        "METRICS_CONFIG_PATH",
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "metricsConfig.json"),
    )

    def as_dict(self) -> Dict[str, Any]:
        """Return settings as a dictionary."""
        return {
            "ANALYSIS_OUTPUT_DIR": self.ANALYSIS_OUTPUT_DIR,
            "MAX_WORKERS": self.MAX_WORKERS,
            "LOG_LEVEL": self.LOG_LEVEL,
            "CACHE_ANALYSIS": self.CACHE_ANALYSIS,
            "METRICS_CONFIG_PATH": self.METRICS_CONFIG_PATH,
        }

    def load_metrics_config(self) -> Dict[str, Any]:
        """
        Load metrics configuration from the configured JSON file.
        
        Returns:
            Dictionary containing the metrics configuration
            
        Raises:
            FileNotFoundError: If the metrics configuration file doesn't exist
            json.JSONDecodeError: If the metrics configuration file contains invalid JSON
        """
        with open(self.METRICS_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)


settings = Settings()
