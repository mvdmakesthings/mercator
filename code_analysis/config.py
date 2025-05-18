from pydantic import BaseSettings

class Settings(BaseSettings):
    ANALYSIS_OUTPUT_DIR: str = "analysis_results"
    PARALLELISM: int = 4
    LOG_LEVEL: str = "INFO"
    RESUME: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
