
import re
from pathlib import Path
from typing import Any

from scraper.client import fetch_articles
from scraper.parser import parse_article
from scraper.logger import get_scrape_logger


OUTPUT_DIR = Path("data/articles")


def safe_log(
    logger: Any,
    level: str,
    message: str,
    *args: Any,
    exc_info: bool = False,
) -> None:
    """Write a log message without affecting the main process."""

    if logger is None:
        return

    try:
        log_method = getattr(logger, level)
        log_method(message, *args, exc_info=exc_info)
    except Exception:
        pass


def make_slug(title: str, article_id: int) -> str:
    """Create a filesystem-safe filename."""

    slug = title.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    slug = slug.strip("-")

    return f"{slug}-{article_id}.md"


def scrape_articles() -> int:
    """Fetch, convert, and save new or updated articles as Markdown."""

    try:
        logger = get_scrape_logger()
    except Exception:
        logger = None

    safe_log(logger, "info", "========== Scrape started ==========")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        articles = fetch_articles()
    except Exception:
        safe_log(
            logger,
            "exception",
            "Failed to fetch articles from Help Center",
            exc_info=True,
        )
        safe_log(logger, "info", "========== Scrape finished with errors ==========")
        raise

    new_count = 0
    updated_count = 0
    skipped_count = 0
    failed_count = 0

    safe_log(logger, "info", "Fetched %d articles", len(articles))

    for article in articles:
        article_id = article.get("id")

        try:
            title = article.get("title", "").strip()

            if not title or not article_id:
                skipped_count += 1
                safe_log(
                    logger,
                    "warning",
                    "Skipped article: missing title or ID | ID: %s",
                    article_id,
                )
                continue

            markdown = parse_article(article)
            filename = make_slug(title, article_id)
            output_path = OUTPUT_DIR / filename

            if not output_path.exists():
                output_path.write_text(markdown, encoding="utf-8")
                new_count += 1

            else:
                existing_content = output_path.read_text(encoding="utf-8")

                if existing_content == markdown:
                    skipped_count += 1
                else:
                    output_path.write_text(markdown, encoding="utf-8")
                    updated_count += 1

        except Exception:
            failed_count += 1
            safe_log(
                logger,
                "exception",
                "Failed to process article | ID: %s",
                article_id,
                exc_info=True,
            )

    total_saved = new_count + updated_count

    safe_log(
        logger,
        "info",
        (
            "Scrape summary | fetched=%d | new=%d | updated=%d "
            "| skipped=%d | failed=%d"
        ),
        len(articles),
        new_count,
        updated_count,
        skipped_count,
        failed_count,
    )

    safe_log(logger, "info", "========== Scrape finished ==========")

    print(
        f"\nFetched: {len(articles)} | "
        f"New: {new_count} | "
        f"Updated: {updated_count} | "
        f"Skipped: {skipped_count} | "
        f"Failed: {failed_count}"
    )

    return total_saved
