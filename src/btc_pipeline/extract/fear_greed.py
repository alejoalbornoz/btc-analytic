"""Extract the Crypto Fear & Greed Index from alternative.me."""

import logging

import pandas as pd
import requests

from btc_pipeline.extract.common import ExtractionError, with_retries

logger = logging.getLogger(__name__)

API_URL = "https://api.alternative.me/fng/"


@with_retries
def fetch_fear_greed(timeout: int) -> pd.DataFrame:
    """Download the full index history. Values stay as text, like in the source."""
    logger.info("Fetching Fear & Greed Index")
    try:
        # limit=0 means "all the history"
        response = requests.get(API_URL, params={"limit": 0, "format": "json"}, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise ExtractionError(f"Fear & Greed request failed: {exc}") from exc

    rows = payload.get("data")
    if not rows:
        raise ExtractionError("Fear & Greed API returned no rows")
    return pd.DataFrame(rows)
