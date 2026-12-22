import pandas as pd

from btc_pipeline import main as pipeline
from btc_pipeline.extract.common import ExtractionError


def test_main_writes_raw_files(monkeypatch, tmp_path):
    fake_data = pd.DataFrame({"value": [1]})
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setattr(pipeline, "fetch_prices", lambda *args: fake_data)
    monkeypatch.setattr(pipeline, "fetch_fear_greed", lambda *args: fake_data)

    assert pipeline.main() == 0
    assert len(list(tmp_path.glob("raw/*/ingestion_date=*/data.parquet"))) == 2


def test_main_returns_1_when_extraction_fails(monkeypatch, tmp_path):
    def broken_fetch(*args):
        raise ExtractionError("source is down")

    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setattr(pipeline, "fetch_prices", broken_fetch)

    assert pipeline.main() == 1


def test_main_returns_2_on_bad_config(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "LOUD")

    assert pipeline.main() == 2
