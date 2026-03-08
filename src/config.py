"""Configuration loaded from .env file via pydantic-settings.

Single source of truth for all config. No credentials required — everything has fallbacks.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Server ───────────────────────────────────────────────────────────
    server_name: str = "ee-mcp-server"
    server_version: str = "0.1.0"
    log_json: bool = True

    # ── GitHub (optional — tools work without it, just rate-limited) ─────
    github_token: str = ""
    github_api_base: str = "https://api.github.com"

    # ── Kubernetes (optional — falls back to error message) ──────────────
    kubeconfig_path: str = ""


# Singleton
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get cached settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
