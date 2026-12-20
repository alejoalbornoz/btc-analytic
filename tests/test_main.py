from btc_pipeline import main as pipeline


def test_main_creates_raw_dir(monkeypatch, tmp_path):
    monkeypatch.setenv("DATA_DIR", str (tmp_path))

    exit_code = pipeline.main()

    assert exit_code == 0
    assert (tmp_path / "raw").is_dir()


def tests_main_returns_2_on_bad_config(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "LOUD")

    assert pipeline.main() == 2 