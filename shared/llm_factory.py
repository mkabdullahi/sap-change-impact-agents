"""Provider-agnostic OpenAI-compatible LLM factory (Gemini default)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from google.adk.models.lite_llm import LiteLlm

DEFAULT_GEMINI_OPENAI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_GEMINI_MODEL = "openai/gemini-2.5-flash"


@dataclass(frozen=True)
class LLMConfig:
    model: str
    base_url: str | None
    api_key: str | None


def load_llm_config() -> LLMConfig:
    """Resolve LLM settings using the OpenAI-compatible standard."""
    raw_model = (
        os.environ.get("LLM_MODEL")
        or os.environ.get("MODEL")
        or DEFAULT_GEMINI_MODEL
    )
    model = raw_model if "/" in raw_model else f"openai/{raw_model}"
    base_url = (
        os.environ.get("LLM_BASE_URL")
        or os.environ.get("OPENAI_API_BASE")
        or os.environ.get("OPENAI_BASE_URL")
        or DEFAULT_GEMINI_OPENAI_BASE_URL
    )
    api_key = (
        os.environ.get("LLM_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("GEMINI_API_KEY")
    )
    return LLMConfig(model=model, base_url=base_url, api_key=api_key)


def create_llm() -> LiteLlm:
    """Create a LiteLlm instance configured for any OpenAI-compatible endpoint."""
    cfg = load_llm_config()
    kwargs: dict[str, str] = {"model": cfg.model}
    if cfg.base_url:
        kwargs["api_base"] = cfg.base_url
    if cfg.api_key:
        kwargs["api_key"] = cfg.api_key
    return LiteLlm(**kwargs)
