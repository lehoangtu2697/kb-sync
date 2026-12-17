
from typing import Any

import requests


BASE_URL = (
    "https://support.optisigns.com"
    "/api/v2/help_center/en-us/articles.json"
)

PER_PAGE = 20
TIMEOUT = 30


def fetch_articles() -> list[dict[str, Any]]:
    """Fetch all public Help Center articles using Zendesk pagination."""

    articles: list[dict[str, Any]] = []
    next_url: str | None = BASE_URL
    params: dict[str, int] | None = {"per_page": PER_PAGE}
    visited_urls: set[str] = set()

    with requests.Session() as session:
        session.headers.update({
            "User-Agent": "KB-Sync/1.0"
        })

        while next_url:
            if next_url in visited_urls:
                raise RuntimeError(
                    f"Pagination loop detected: {next_url}"
                )

            visited_urls.add(next_url)

            response = session.get(
                next_url,
                params=params,
                timeout=TIMEOUT,
            )
            response.raise_for_status()

            data = response.json()
            page_articles = data.get("articles")

            if not isinstance(page_articles, list):
                raise ValueError(
                    "Invalid API response: 'articles' is missing."
                )

            articles.extend(page_articles)

            print(
                f"Fetched {len(page_articles)} articles "
                f"(total: {len(articles)})"
            )

            next_url = data.get("next_page")
            params = None

    return articles
