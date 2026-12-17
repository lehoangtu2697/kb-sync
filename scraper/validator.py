
from pathlib import Path

from bs4 import BeautifulSoup


ARTICLES_DIR = Path("data/articles")


def validate_articles() -> None:
    files = sorted(ARTICLES_DIR.glob("*.md"))

    empty_files = []
    missing_url = []
    missing_updated_at = []
    duplicate_urls = {}

    for file in files:
        content = file.read_text(encoding="utf-8")

        if not content.strip():
            empty_files.append(file.name)
            continue

        if "Article URL:" not in content:
            missing_url.append(file.name)

        if "Last Updated:" not in content:
            missing_updated_at.append(file.name)

        for line in content.splitlines():
            if line.startswith("Article URL:"):
                url = line.removeprefix("Article URL:").strip()
                duplicate_urls[url] = duplicate_urls.get(url, 0) + 1

    duplicates = [
        url for url, count in duplicate_urls.items()
        if count > 1
    ]

    print(f"Total Markdown files: {len(files)}")
    print(f"Empty files: {len(empty_files)}")
    print(f"Missing Article URL: {len(missing_url)}")
    print(f"Missing Last Updated: {len(missing_updated_at)}")
    print(f"Duplicate URLs: {len(duplicates)}")

    if empty_files:
        print("\nEmpty files:", empty_files)

    if missing_url:
        print("\nFiles missing URL:", missing_url)

    if missing_updated_at:
        print("\nFiles missing Last Updated:", missing_updated_at)

    if duplicates:
        print("\nDuplicate URLs:", duplicates)
