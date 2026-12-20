"""Project settings, loaded from enviroment variables"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# src/btc_pipeline/config.py -> parents[2] is the repo root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load a local .env file if it exists. Real env vars always win.
load_dotenv(PROJECT_ROOT / ".env")

VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@dataclass(frozen=True)
class Settings:
    """All the settings the pipeline needs, in one place"""

    data_dir: Path
    log_level: str
    btc_ticker: str
    start_date: str
    request_timeout_seconds: int

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def warehouse_path(self) -> Path:
        return self.data_dir / "warehouse.duckdb"


def get_settings() -> Settings:
    """Build the settings from env vars, with safe defaults.

    Raises:
        ValueError: if a setting has an invalid value.
    """
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    if log_level not in VALID_LOG_LEVELS:
        raise ValueError(f"LOG_LEVEL must be one of {sorted(VALID_LOG_LEVELS)}, got '{log_level}'")

    # Relative paths are resolved from the repo root, so the result
    # does not depend on the folder where you run the command.

    data_dir = Path(os.getenv("DATA_DIR", "data"))
    if not data_dir.is_absolute():
        data_dir = PROJECT_ROOT / data_dir

        # Env vars are always text, so we convert and validate here.
    raw_timeout = os.getenv("REQUEST_TIMEOUT_SECONDS", "30")
    error_message = f"REQUEST_TIMEOUT_SECONDS must be a positive integer, got '{raw_timeout}'"

    try:
        request_timeout_seconds = int(raw_timeout)
    except ValueError as exc:
        raise ValueError(error_message) from exc

    if request_timeout_seconds <= 0:
        raise ValueError(error_message)

    return Settings(
        data_dir=data_dir,
        log_level=log_level,
        btc_ticker=os.getenv("BTC_TICKER", "BTC-USD"),
        start_date=os.getenv("START_DATE", "2014-09-17"),
        request_timeout_seconds=request_timeout_seconds,
    )
