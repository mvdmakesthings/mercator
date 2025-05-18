"""
Environment variable-based configuration using Pydantic.
"""

from pydantic import BaseSettings

class Settings(BaseSettings):
    """
    Configuration settings for the code analysis toolkit.
    """
    ANALYSIS_OUTPUT_DIR: str = "analysis_results"
    PARALLELISM: int = 4
    LOG_LEVEL: str = "INFO"
    RESUME: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
