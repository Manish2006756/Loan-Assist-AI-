from functools import lru_cache
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-flash-latest"
    gemini_timeout_seconds: int = Field(90, ge=1, le=180)
    database_url: str = "sqlite:///./loanassist.db"
    secret_key: SecretStr
    access_token_expire_minutes: int = Field(30, ge=1, le=1440)
    max_agent_iterations: int = Field(6, ge=1, le=20)
    history_limit: int = Field(20, ge=2, le=100)
    debug: bool = False

    @field_validator("secret_key")
    @classmethod
    def strong_secret(cls, value):
        if len(value.get_secret_value()) < 32:
            raise ValueError("Set SECRET_KEY to at least 32 random characters")
        return value


@lru_cache
def settings():
    return Settings()
