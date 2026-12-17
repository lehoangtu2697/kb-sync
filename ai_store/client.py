
import os

from dotenv import load_dotenv
from google import genai


load_dotenv()


def get_client() -> genai.Client:
    """Create a Gemini API client."""

    api_key = os.getenv("AI_API_KEY")

    if not api_key:
        raise ValueError("AI_API_KEY is not configured.")

    return genai.Client(api_key=api_key)


def create_file_search_store() -> str:
    """Create a Gemini File Search Store."""

    client = get_client()

    store = client.file_search_stores.create(
        config={
            "display_name": "optisigns-support-kb",
            "embedding_model": "models/gemini-embedding-2",
        }
    )

    print(f"Created File Search Store: {store.name}")

    return store.name


def fetch_articles() -> list:
    """Fetch all documents from the Gemini File Search Store."""

    store_id = os.getenv("AI_STORE_ID")
    if not store_id:
        raise ValueError("AI_STORE_ID is not configured.")

    client = get_client()

    try:
        pager = client.file_search_stores.documents.list(
            parent=store_id,
            config={"page_size": 20},
        )

        documents = list(pager)

        print(f"Fetched {len(documents)} Gemini documents.")

        return documents

    finally:
        client.close()