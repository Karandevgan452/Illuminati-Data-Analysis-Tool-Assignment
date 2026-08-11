from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    # LLM Settings
    GROQ_API_KEY: str = "gsk_dummy_groq_api_key_placeholder"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Dataset Settings
    DATASET_PATH: str = "QSR_Agentic_Insights_Dataset.xlsx"

    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    ENV: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def dataset_absolute_path(self) -> Path:
        p = Path(self.DATASET_PATH)
        if not p.is_absolute():
            # Workspace root relative search
            root = Path(__file__).resolve().parent.parent.parent.parent
            candidate = root / self.DATASET_PATH
            if candidate.exists():
                return candidate
            # Backend root fallback
            candidate_backend = Path(__file__).resolve().parent.parent.parent / self.DATASET_PATH
            if candidate_backend.exists():
                return candidate_backend
        return p


settings = Settings()
