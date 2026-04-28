from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "HireSense AI"
    openai_api_key: str = ""
    upload_dir: str = "data/uploads"
    max_pdf_size_mb: int = 10

    database_url: str = "sqlite:///./data/hiresense.db"
    jwt_secret: str = "dev-secret-change-me-in-production"
    jwt_expire_minutes: int = 60 * 24 * 7  # 1 week


settings = Settings()
