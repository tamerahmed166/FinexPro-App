from pathlib import Path
from typing import Any, List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_SQLITE = f"sqlite:///{(_BACKEND_ROOT / 'finexpro.db').as_posix()}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "FinexPro"
    DATABASE_URL: str = _DEFAULT_SQLITE
    SECRET_KEY: str = "change-me-in-production-set-FINEXPRO_SECRET_KEY"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: List[str] = ["*"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def split_cors(cls, v: Any) -> Any:
        if isinstance(v, str):
            s = v.strip()
            if s == "*":
                return ["*"]
            return [x.strip() for x in s.split(",") if x.strip()]
        return v


settings = Settings()
