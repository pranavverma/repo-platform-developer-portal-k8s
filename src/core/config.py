from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # SQLite by default so there's no infrastructure requirement for local dev.
    # Override with DATABASE_URL=postgresql://... for production.
    database_url: str = "sqlite:///./portal.db"

    # When disabled, the K8s client initialises but immediately marks itself
    # unavailable so all cluster-dependent fields return safe empty values.
    k8s_enabled: bool = True

    api_debug: bool = False


settings = Settings()
