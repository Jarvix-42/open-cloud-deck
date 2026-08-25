from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_prefix="OCD_",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "OpenCloudDeck API"
    environment: str = "development"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    aws_region: str = "ap-south-1"
    aws_profile: str | None = None
    aws_role_arn: str | None = None
    aws_external_id: str | None = None
    aws_allow_mutations: bool = False
    external_plugins_enabled: bool = False

    @field_validator("aws_profile", "aws_role_arn", "aws_external_id", mode="before")
    @classmethod
    def blank_string_is_unset(cls, value: object) -> object:
        return None if value == "" else value


@lru_cache
def get_settings() -> Settings:
    return Settings()
