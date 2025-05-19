"""
Environment variable-based configuration using os.environ.
"""
import os
from typing import Any

def get_env(key, default, cast_type: Any = str):
    """Get an environment variable and cast it to the given type."""
    value = os.environ.get(key, default)
    try:
        return cast_type(value)
    except Exception:  # pylint: disable=broad-except
        return default

class Settings:
    """
    Configuration settings for the code analysis toolkit, loaded from environment variables.
    """
    ANALYSIS_OUTPUT_DIR = get_env("ANALYSIS_OUTPUT_DIR", "analysis_results")
    MAX_WORKERS = get_env("MAX_WORKERS", 4, int)
    LOG_LEVEL = get_env("LOG_LEVEL", "WARNING")
    CACHE_ANALYSIS = get_env("CACHE_ANALYSIS", "True").lower() in ("true", "1", "yes")

    def as_dict(self):
        """Return settings as a dictionary."""
        return {
            "ANALYSIS_OUTPUT_DIR": self.ANALYSIS_OUTPUT_DIR,
            "MAX_WORKERS": self.MAX_WORKERS,
            "LOG_LEVEL": self.LOG_LEVEL,
            "CACHE_ANALYSIS": self.CACHE_ANALYSIS,
        }

settings = Settings()
