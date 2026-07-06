"""
Application configuration loaded from environment variables and .env file.

Set LLM_PROVIDER to ``anthropic`` or ``openai``, or leave it unset to
auto-detect from whichever API key is present.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root (same directory as this file).
_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(_ENV_PATH)


@dataclass(frozen=True)
class Settings:
    """Resolved runtime settings for LLM access."""

    provider: str
    model: str
    anthropic_api_key: str | None
    openai_api_key: str | None


def _resolve_provider() -> str:
    """
    Determine which LLM provider to use.

    Priority: explicit LLM_PROVIDER env var, then whichever API key is set.
    Raises ValueError when no usable configuration is found.
    """
    explicit = os.getenv("LLM_PROVIDER", "").strip().lower()
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "").strip() or None
    openai_key = os.getenv("OPENAI_API_KEY", "").strip() or None

    if explicit:
        if explicit not in ("anthropic", "openai"):
            raise ValueError(
                f"LLM_PROVIDER must be 'anthropic' or 'openai', got '{explicit}'."
            )
        if explicit == "anthropic" and not anthropic_key:
            raise ValueError(
                "LLM_PROVIDER is 'anthropic' but ANTHROPIC_API_KEY is not set."
            )
        if explicit == "openai" and not openai_key:
            raise ValueError(
                "LLM_PROVIDER is 'openai' but OPENAI_API_KEY is not set."
            )
        return explicit

    if anthropic_key and openai_key:
        raise ValueError(
            "Both ANTHROPIC_API_KEY and OPENAI_API_KEY are set. "
            "Set LLM_PROVIDER to 'anthropic' or 'openai' to choose one."
        )
    if anthropic_key:
        return "anthropic"
    if openai_key:
        return "openai"

    raise ValueError(
        "No API key found. Copy .env.example to .env and set "
        "ANTHROPIC_API_KEY or OPENAI_API_KEY."
    )


def _resolve_model(provider: str) -> str:
    """Return the model name for the chosen provider."""
    if provider == "anthropic":
        return os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6").strip()
    return os.getenv("OPENAI_MODEL", "gpt-4o").strip()


def get_settings() -> Settings:
    """Load and return validated application settings."""
    provider = _resolve_provider()
    return Settings(
        provider=provider,
        model=_resolve_model(provider),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip() or None,
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip() or None,
    )
