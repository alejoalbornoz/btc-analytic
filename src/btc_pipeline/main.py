import logging
import sys
from datetime import UTC, datetime

from btc_pipeline.config import Settings, get_settings
from btc_pipeline.extract.common import write_raw_partition
from btc_pipeline.extract.fear_greed import fetch_fear_greed
from btc_pipeline.extract.prices import fetch_prices
from btc_pipeline.logging_config import setup_logging

logger = logging.getLogger(__name__)


def run(settings: Settings) -> None:
    """Run all pipeline steps in order."""
    # Always use UTC: GitHub Actions servers and crypto daily candles use it too.
    ingestion_date = datetime.now(UTC).date()
    timeout = settings.request_timeout_seconds

    prices = fetch_prices(settings.btc_ticker, settings.start_date, timeout)
    write_raw_partition(prices, settings.raw_dir, "btc_prices", ingestion_date)

    fear_greed = fetch_fear_greed(timeout)
    write_raw_partition(fear_greed, settings.raw_dir, "fear_greed", ingestion_date)


def main() -> int:
    """Return an exit code: 0 = OK, 1 = pipeline error, 2 = bad config."""
    try:
        settings = get_settings()
    except ValueError as exc:
        # Logging is not set up yet, so we write directly to stderr.
        print(f"Invalid configuration: {exc}", file=sys.stderr)
        return 2

    setup_logging(settings.log_level)
    logger.info("Pipeline started (ticker=%s)", settings.btc_ticker)

    try:
        run(settings)
    except Exception:
        # logger.exception also writes the full traceback
        logger.exception("Pipeline failed")
        return 1

    logger.info("Pipeline finished Ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
