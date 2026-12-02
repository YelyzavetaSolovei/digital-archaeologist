import pytest

from archaeologist.config import load_config


def test_token_from_env(monkeypatch):
    token = "ARCH000000000000000000000000000000000000"  # gitleaks:allow
    monkeypatch.setenv("ARCHAEOLOGIST_MAPS_KEY", token)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    assert load_config()["ARCHAEOLOGIST_MAPS_KEY"].startswith("ARCH")


def test_missing_variable_stops_app_without_leaking_values(monkeypatch):
    monkeypatch.delenv("ARCHAEOLOGIST_MAPS_KEY", raising=False)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    with pytest.raises(SystemExit) as exc:
        load_config()
    assert "ARCHAEOLOGIST_MAPS_KEY" in str(exc.value)
    assert "sqlite" not in str(exc.value)
