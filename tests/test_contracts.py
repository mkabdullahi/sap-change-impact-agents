import importlib.util
import pathlib

import pytest

from shared.schemas import JudgeFeedback


def test_judge_feedback_schema():
    fb = JudgeFeedback(status="pass", risk_tier="high", feedback="All controls covered.")
    assert fb.status == "pass"
    assert fb.risk_tier == "high"


def test_judge_feedback_rejects_invalid_status():
    with pytest.raises(ValueError):
        JudgeFeedback(status="maybe", risk_tier="low", feedback="Invalid")


def test_llm_factory_defaults_to_gemini_openai_endpoint(monkeypatch):
    if importlib.util.find_spec("google.adk") is None:
        pytest.skip("google-adk not installed in current interpreter")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("MODEL", raising=False)
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_API_BASE", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)

    from shared.llm_factory import (
        DEFAULT_GEMINI_MODEL,
        DEFAULT_GEMINI_OPENAI_BASE_URL,
        load_llm_config,
    )

    cfg = load_llm_config()
    assert cfg.model == DEFAULT_GEMINI_MODEL
    assert cfg.base_url == DEFAULT_GEMINI_OPENAI_BASE_URL


def test_fixture_is_valid_json():
    import json

    fixture = pathlib.Path(__file__).parent.parent / "fixtures" / "sample_transport_change.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    assert data["transport_id"] == "S4DK904218"
