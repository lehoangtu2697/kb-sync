
import re
from pathlib import Path

from scraper.client import fetch_articles
from scraper.parser import parse_article


OUTPUT_DIR = Path("data/articles")


def make_slug(title: str, article_id: int) -> str:
    """Create a filesystem-safe filename."""

    slug = title.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    slug = slug.strip("-")

    return f"{slug}-{article_id}.md"


def scrape_articles() -> int:
    """Fetch, convert, and save all articles as Markdown."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    articles = fetch_articles()
    saved_count = 0

    for article in articles:
        try:
            title = article.get("title", "").strip()
            article_id = article.get("id")

            if not title or not article_id:
                print(f"Skipped article: missing title or ID")
                continue

            markdown = parse_article(article)
            filename = make_slug(title, article_id)

            output_path = OUTPUT_DIR / filename
            output_path.write_text(markdown, encoding="utf-8")

            saved_count += 1

        except Exception as error:
            print(
                f"Failed to process article "
                f"{article.get('id')}: {error}"
            )

    print(f"\nSaved {saved_count}/{len(articles)} articles.")

    return saved_count
