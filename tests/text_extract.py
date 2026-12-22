from datetime import date

import pandas as pd
import pytest
import requests

from btc_pipeline.extract import fear_greed, prices
from btc_pipeline.extract.common import ExtractionError, write_raw_partition


def make_fake_ticker(responses):
    """Build a fake yf.Ticker that returns one response per call."""
    calls = iter(responses)

    class FakeTicker:
        def __init__(self, ticker):
            pass

        def history(self, **kwargs):
            return next(calls)

    return FakeTicker


def sample_history():
    index = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], tz="UTC", name="Date")
    columns = ["Open", "High", "Low", "Close", "Volume"]
    return pd.DataFrame([[1.0, 2.0, 0.5, 1.5, 10], [1.5, 3.0, 1.0, 2.5, 20]], index, columns)


def test_write_raw_partition_is_idempotent(tmp_path):
    df = pd.DataFrame({"value": [1, 2]})
    day = date(2024, 1, 31)

    write_raw_partition(df, tmp_path, "demo", day)
    path = write_raw_partition(df, tmp_path, "demo", day)

    assert path == tmp_path / "demo" / "ingestion_date=2024-01-31" / "data.parquet"
    assert list(path.parent.iterdir()) == [path]  # one file, no temp files left
    assert len(pd.read_parquet(path)) == 2


def test_fetch_prices_retries_after_empty_response(monkeypatch):
    fake = make_fake_ticker([pd.DataFrame(), sample_history()])
    monkeypatch.setattr(prices.yf, "Ticker", fake)

    df = prices.fetch_prices("BTC-USD", "2024-01-01", timeout=5)

    assert len(df) == 2
    assert "Date" in df.columns


def test_fetch_prices_fails_after_three_empty_responses(monkeypatch):
    monkeypatch.setattr(prices.yf, "Ticker", make_fake_ticker([pd.DataFrame()] * 3))

    with pytest.raises(ExtractionError, match="no rows"):
        prices.fetch_prices("BTC-USD", "2024-01-01", timeout=5)


def test_fetch_fear_greed_converts_network_errors(monkeypatch):
    def fake_get(*args, **kwargs):
        raise requests.ConnectionError("no internet")

    monkeypatch.setattr(fear_greed.requests, "get", fake_get)

    with pytest.raises(ExtractionError, match="no internet"):
        fear_greed.fetch_fear_greed(timeout=5)
