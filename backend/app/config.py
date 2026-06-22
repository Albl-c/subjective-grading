from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "主观题自动评阅"
    debug: bool = True
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 60 * 24

    database_url: str = f"sqlite:///{(PROJECT_ROOT / 'data' / 'grading.db').as_posix()}"

    upload_dir: Path = PROJECT_ROOT / "uploads"
    templates_dir: Path = PROJECT_ROOT / "templates"
    samples_dir: Path = PROJECT_ROOT / "samples"

    max_files_per_job: int = 50
    max_file_size_mb: int = 5
    max_total_size_mb: int = 200

    embedding_model_name: str = "BAAI/bge-small-zh-v1.5"
    # 相似度 -> 得分比例分段（下限, 得分占满分比例）
    score_segments: list[tuple[float, float]] = [
        (0.85, 1.0),
        (0.70, 0.85),
        (0.55, 0.65),
        (0.0, 0.45),
    ]

    question_header_patterns: list[str] = [
        r"^【\s*(\d+)\s*】\s*$",
        r"^(\d+)\.\s*$",
        r"^第\s*(\d+)\s*题\s*$",
    ]


settings = Settings()
