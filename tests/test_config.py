import pytest

from btc_pipeline.config import PROJECT_ROOT, get_settings


def test_default_settings(monkeypatch):
    #Remove env vars so we test the real default

    for var in ["DATA_DIR", "LOG_LEVEL", "BTC_TICKER", "START_DATA"]:
        monkeypatch.delenv(var, raising=False)

    settings = get_settings()

    assert settings.data_dir == PROJECT_ROOT / "data"
    assert settings.log_level == "INFO"
    assert settings.btc_ticker == "BTC-USD"
    assert settings.warehouse_path == PROJECT_ROOT / "data" / "warehouse.duckdb"

def test_env_vars_override_defaults(monkeypatch, tmp_path):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("LOG_LEVEL", "debug")

    settings = get_settings()

    assert settings.data_dir == tmp_path
    assert settings.log_level == "DEBUG"
    assert settings.raw_dir == tmp_path / "raw"


def test_invalid_log_level_raises(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "LOUD")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        get_settings()