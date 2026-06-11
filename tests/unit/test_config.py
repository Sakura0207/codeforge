import pytest
from codeforge.core.config import Config, load_config

def test_config_defaults():
    cfg = load_config({"api_key": "sk-test"})
    assert cfg.model == "claude-sonnet-4-20250514"
    assert cfg.max_tokens == 4096
    assert cfg.workspace is not None

def test_config_from_env_overrides(monkeypatch):
    monkeypatch.setenv("CODEFORGE_MODEL", "claude-opus-4-8")
    cfg = load_config({"api_key": "sk-test"})
    assert cfg.model == "claude-opus-4-8"

def test_config_api_key_required(monkeypatch):
    monkeypatch.delenv("CODEFORGE_API_KEY", raising=False)
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        load_config({})
