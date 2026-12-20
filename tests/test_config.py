import pytest

from btc_pipeline.config import PROJECT_ROOT, get_settings


def test_default_settings(monkeypatch):
    # Remove env vars so we test the real default

    for var in ["DATA_DIR", "LOG_LEVEL", "BTC_TICKER", "START_DATA", "REQUEST_TIMEOUT_SECONDS"]:
        monkeypatch.delenv(var, raising=False)

    settings = get_settings()

    assert settings.data_dir == PROJECT_ROOT / "data"
    assert settings.log_level == "INFO"
    assert settings.btc_ticker == "BTC-USD"
    assert settings.warehouse_path == PROJECT_ROOT / "data" / "warehouse.duckdb"
    assert settings.request_timeout_seconds == 30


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


def test_valid_request_timeout(monkeypatch):
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "10")

    assert get_settings().request_timeout_seconds == 10


@pytest.mark.parametrize("bad_value", ["abc", "0", "-5"])
def test_invalid_request_timeout_raises(monkeypatch, bad_value):
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", bad_value)

    with pytest.raises(ValueError, match="REQUEST_TIMEOUT_SECONDS"):
        get_settings()
