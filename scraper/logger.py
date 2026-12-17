
import logging
from datetime import date, datetime, timedelta
from pathlib import Path


LOG_DIR = Path("logs/scrape")
RETENTION_DAYS = 15


def cleanup_old_logs() -> None:
    """Keep only the latest 15 calendar days of scrape logs."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    cutoff_date = date.today() - timedelta(days=RETENTION_DAYS - 1)

    for log_file in LOG_DIR.glob("*.log"):
        try:
            log_date = date.fromisoformat(log_file.stem)

            if log_date < cutoff_date:
                log_file.unlink()

        except ValueError:
            # Ignore files that do not follow YYYY-MM-DD.log.
            continue


def get_scrape_logger() -> logging.Logger:
    """Get a logger that writes to today's log file."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now().date()
    log_file = LOG_DIR / f"{today.isoformat()}.log"

    logger = logging.getLogger("kb_sync.scrape")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Avoid duplicate handlers.
    if not logger.handlers:
        handler = logging.FileHandler(
            log_file,
            encoding="utf-8",
        )

        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )

        logger.addHandler(handler)

    cleanup_old_logs()

    return logger
