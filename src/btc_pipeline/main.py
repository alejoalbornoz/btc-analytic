import logging
import sys 


from btc_pipeline.config import Settings, get_settings
from btc_pipeline.logging_config import setup_logging

logger = logging.getLogger(__name__)

def run (settings: Settings) -> None: 
    """Run all pipeline steps in order. We add real steps in the next stages."""

    settings.raw_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Raw data folder ready: %s", settings.raw_dir)

def main() -> int: 
    """Return an exit code: 0 = OK, 1 = pipeline error, 2 = bad config."""
    try:
        settings = get_settings()
    except  ValueError as exc:
        # Logging is not set up yet, so we write directly to stderr.
        print(f"Invalid configuration: {exc}",
              file=sys.stderr)
        return 2

    setup_logging(settings.log_level)
    logger.info("Pipeline started (ticker=%s)",
                settings.btc_ticker)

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