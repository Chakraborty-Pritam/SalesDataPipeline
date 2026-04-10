from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _project_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PIPELINE_", extra="ignore")

    project_root: Path = _project_root()
    data_dir: Path | None = None
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    auto_ingest_seconds: int = 0  # 0 = disabled; e.g. 120 for demo
    incremental_batch_size: int = 8
    mock_api_default_batch: int = 5

    def model_post_init(self, __context: object) -> None:
        if self.data_dir is None:
            object.__setattr__(self, "data_dir", self.project_root / "data")


def get_settings() -> Settings:
    return Settings()
