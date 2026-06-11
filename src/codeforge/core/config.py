from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CODEFORGE_",
        env_file=".env",
        extra="ignore",
    )

    # LLM
    api_key: str = ""
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096
    max_context_tokens: int = 200_000
    reserve_output_tokens: int = 16_000

    # Workspace
    workspace: str = str(Path.cwd())
    data_dir: str = str(Path.home() / ".codeforge" / "data")

    # Router
    router_recall_top_k: int = 20
    router_recall_threshold: float = 0.5
    router_rerank_threshold: float = 0.7

    # Memory
    memory_retrieve_k: int = 5
    memory_similarity_threshold: float = 0.6

    # Security
    risk_threshold: float = 0.7
    approval_timeout: int = 120

    # Logging
    log_level: str = "INFO"
    log_file: str = ""


def load_config(overrides: dict | None = None) -> Config:
    """Load config from env vars + .env file, apply overrides."""
    cfg = Config()
    if overrides:
        for k, v in overrides.items():
            if hasattr(cfg, k) and v:
                setattr(cfg, k, v)
    if not cfg.api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not set. Set the env var or pass api_key in config."
        )
    return cfg
