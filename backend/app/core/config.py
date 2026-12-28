import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = os.environ.get("PROJECT_NAME", "Vlan API")
    VERSION: str = os.environ.get("VERSION", "1.0.0")
    API_V1_STR: str = os.environ.get("API_V1_STR", "/api/v1")

    SECRET_KEY: str = os.environ.get("SECRET_KEY", "")
    ALGORITHM: str = os.environ.get("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 jours

    BACKEND_CORS_ORIGINS: List[str] = [
        os.environ.get("BACKEND_CORS_ORIGINS", "http://127.0.0.1:8000"),
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ]

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("SECRET_KEY doit contenir au moins 32 caractères.")
        return value

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if not v:
                return []
            # Si c'est du JSON
            if v.startswith("["):
                import json
                return json.loads(v)
            # Sinon, sépare par virgule
            return [origin.strip() for origin in v.split(",")]
        return v

    ASYNC_DATABASE_URL: str = os.environ.get(
        "ASYNC_DATABASE_URL", 
        "postgresql+asyncpg://postgres:postgres@localhost:5432/portfolio",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()