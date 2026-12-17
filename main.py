
import sys
from datetime import datetime, timezone

from scraper.exporter import scrape_articles
from scraper.logger import get_scrape_logger
from scraper.validator import validate_articles
from vector_store.uploader import sync_all_articles


def main() -> int:
    """Run the daily knowledge base synchronization job."""

    logger = get_scrape_logger()

    started_at = datetime.now(timezone.utc)

    logger.info("=" * 60)
    logger.info("KB-SYNC: DAILY JOB STARTED")
    logger.info(f"Started at: {started_at.isoformat()}")

    try:
        # Step 1: Scrape website and export Markdown.
        logger.info("Step 1/3: Scraping articles...")
        scrape_articles()

        # Step 2: Validate exported Markdown files.
        logger.info("Step 2/3: Validating articles...")
        validate_articles()

        # Step 3: Upload new and updated articles to Gemini.
        logger.info("Step 3/3: Synchronizing Gemini File Search...")
        sync_counts = sync_all_articles()

        finished_at = datetime.now(timezone.utc)
        duration = finished_at - started_at

        logger.info(f"Finished at: {finished_at.isoformat()}")
        logger.info(f"Duration: {duration}")
        logger.info(f"Upload summary: {sync_counts}")
        logger.info("KB-SYNC: DAILY JOB COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

        return 0

    except Exception:
        logger.exception("KB-SYNC: DAILY JOB FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
