from pathlib import Path
from typing import List, Optional, Tuple

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_SQLITE = f"sqlite:///{(_BACKEND_ROOT / 'finexpro.db').as_posix()}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "FinexPro"
    ENVIRONMENT: str = "development"
    # قاعدة قديمة (اختياري): مزامنة أولية من finexpro.db — يُفضّل SQLite فقط
    DATABASE_URL: str = _DEFAULT_SQLITE
    # إنتاج: عناوين PostgreSQL منفصلة (أو اتركها فارغة للتطوير على SQLite)
    REGISTRY_DATABASE_URL: Optional[str] = None
    PLATFORM_DATABASE_URL: Optional[str] = None
    # قاعدة واحدة على PostgreSQL؛ كل شركة في schema اسمها tenant_<id>
    TENANT_DATABASE_URL: Optional[str] = None
    SECRET_KEY: str = "change-me-in-production-set-FINEXPRO_SECRET_KEY"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    # حمل التجديد: دوران + إبطال على مستوى المستخدم أو العائلة (registry.db)
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    # اسم كوكي رمز التجديد (HttpOnly، المسار /api/v1)
    REFRESH_COOKIE_NAME: str = "finexpro_refresh"
    # نص من .env (مفصول بفواصل) — لا تستخدم List هنا لأن pydantic-settings يمرّر القيمة عبر json.loads()
    cors_origins_raw: str = Field(default="*", validation_alias="CORS_ORIGINS")

    @computed_field
    @property
    def CORS_ORIGINS(self) -> List[str]:
        s = (self.cors_origins_raw or "").strip()
        if not s or s == "*":
            return ["*"]
        return [x.strip() for x in s.split(",") if x.strip()]


settings = Settings()


def validate_runtime_settings(s: Settings) -> Tuple[List[str], List[str]]:
    """
    Runtime config guardrails.
    Returns (errors, warnings) where:
    - errors should block startup
    - warnings are informational
    """
    errors: List[str] = []
    warnings: List[str] = []

    env = (s.ENVIRONMENT or "development").strip().lower()
    is_prod = env in {"prod", "production"}

    du = (s.DATABASE_URL or "").strip()
    reg = (s.REGISTRY_DATABASE_URL or "").strip()
    if not du and not reg:
        errors.append("Set DATABASE_URL (legacy) and/or REGISTRY_DATABASE_URL.")
    elif is_prod and du and du.lower().startswith("sqlite"):
        errors.append("DATABASE_URL must not use sqlite in production.")

    if is_prod:
        for label, url in (
            ("REGISTRY_DATABASE_URL", s.REGISTRY_DATABASE_URL),
            ("PLATFORM_DATABASE_URL", s.PLATFORM_DATABASE_URL),
            ("TENANT_DATABASE_URL", s.TENANT_DATABASE_URL),
        ):
            if not url or not str(url).strip():
                errors.append(f"{label} is required in production (PostgreSQL).")
            elif not str(url).strip().lower().startswith("postgresql"):
                errors.append(f"{label} must use postgresql in production.")

    if not s.SECRET_KEY or not s.SECRET_KEY.strip():
        errors.append("SECRET_KEY is required.")
    else:
        if s.SECRET_KEY == "change-me-in-production-set-FINEXPRO_SECRET_KEY":
            msg = "SECRET_KEY is using default value."
            if is_prod:
                errors.append(msg)
            else:
                warnings.append(msg)
        if is_prod and len(s.SECRET_KEY.strip()) < 32:
            errors.append("SECRET_KEY must be at least 32 characters in production.")

    if not s.CORS_ORIGINS:
        errors.append("CORS_ORIGINS is required.")
    elif "*" in s.CORS_ORIGINS:
        msg = "CORS_ORIGINS contains '*'."
        if is_prod:
            errors.append(f"{msg} Wildcard is not allowed in production.")
        else:
            warnings.append(msg)

    if s.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
        errors.append("ACCESS_TOKEN_EXPIRE_MINUTES must be greater than zero.")

    if (s.REFRESH_TOKEN_EXPIRE_DAYS or 0) <= 0:
        errors.append("REFRESH_TOKEN_EXPIRE_DAYS must be greater than zero.")

    return errors, warnings
