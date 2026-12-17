
import sys

from scraper.client import fetch_articles as fetch_zendesk_articles
from ai_store.client import fetch_articles as fetch_gemini_articles
from ai_store.uploader import sync_all_articles


def main() -> int:
    """Run the daily knowledge base synchronization job."""

    try:
        # Step 1: Fetch all Zendesk articles.
        print("Step 1/3: Fetching Zendesk articles...")
        zendesk_articles = fetch_zendesk_articles()
        print(f"Fetched {len(zendesk_articles)} Zendesk articles.")

        # Step 2: Fetch all Gemini documents.
        print("Step 2/3: Fetching Gemini documents...")
        gemini_documents = fetch_gemini_articles()
        print(f"Fetched {len(gemini_documents)} Gemini documents.")

        # Step 3: Synchronize articles with Gemini.
        print("Step 3/3: Synchronizing articles...")
        sync_counts = sync_all_articles(
            zendesk_articles=zendesk_articles,
            gemini_documents=gemini_documents,
        )

        print(f"Sync completed: {sync_counts}")

        return 0

    except Exception as error:
        print(f"Sync failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
