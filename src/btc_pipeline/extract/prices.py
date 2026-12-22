"""Extract daily BTC prices from Yahoo Finance."""

import logging

import pandas as pd
import yfinance as yf

from btc_pipeline.extract.common import ExtractionError, with_retries

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"Date", "Open", "High", "Low", "Close", "Volume"}


@with_retries
def fetch_prices(ticker: str, start_date: str, timeout: int) -> pd.DataFrame:
    """Download the full daily price history, exactly as the source sends it."""
    logger.info("Fetching prices for %s since %s", ticker, start_date)
    try:
        df = yf.Ticker(ticker).history(
            start=start_date, interval="1d", auto_adjust=False, timeout=timeout
        )
    except Exception as exc:
        # yfinance can raise many error types, so we convert them to one.
        raise ExtractionError(f"Yahoo Finance request failed: {exc}") from exc

    # yfinance often returns an empty table instead of raising an error.
    if df.empty:
        raise ExtractionError(f"Yahoo Finance returned no rows for '{ticker}'")

    df = df.reset_index()  # "Date" is the index, we want it as a column
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ExtractionError(f"Missing price columns: {sorted(missing)}")
    return df
