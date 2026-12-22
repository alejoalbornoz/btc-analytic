"""Shared helpers for all extractors: errors, retries and raw storage."""

import logging
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)


class ExtractionError(Exception):
    """Raised when a source fails or returns unusable data."""


# Try 3 times. Wait longer after each failure, so we do not overload the API.
with_retries = retry(
    retry=retry_if_exception_type(ExtractionError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, max=30),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)


def write_raw_partition(df: pd.DataFrame, raw_dir: Path, source: str, ingestion_date: date) -> Path:
    partition_dir = raw_dir / source / f"ingestion_date={ingestion_date.isoformat()}"

    partition_dir.mkdir(parents=True, exist_ok=True)
    path = partition_dir / "data.parquet"
    # Write to a temp file first. If the process dies, the old file stays safe.

    tmp_path = partition_dir / "date.parquet.tmp"

    df.assign(_ingested_at=datetime.now(UTC)).to_parquet(tmp_path, index=False)
    tmp_path.replace(path)

    logger.info("Saved %d rows to %s", len(df), path)
    return path
