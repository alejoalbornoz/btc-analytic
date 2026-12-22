import pytest


@pytest.fixture(autouse=True)
def no_retry_sleep(monkeypatch):
    """Skip the real waiting time between retries, so tests are fast."""
    monkeypatch.setattr("tenacity.nap.time.sleep", lambda seconds: None)
