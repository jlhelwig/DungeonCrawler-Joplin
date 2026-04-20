from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Auth
    secret_key: str = "changeme-replace-with-secrets-token-hex-32-output"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Database
    database_path: str = "dungeoncrawler.db"

    # CORS — comma-separated string; explicit origins only, no wildcards (Tier 1 S2)
    cors_origins: str = "http://localhost:3000,http://localhost:8000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
