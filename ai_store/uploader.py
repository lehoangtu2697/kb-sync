
import hashlib
import io
import os
import re
import time

from dotenv import load_dotenv

from scraper.parser import parse_article
from ai_store.client import get_client


load_dotenv()


def extract_article_id(display_name: str) -> str | None:
    """Extract Zendesk article ID from a Gemini document display name."""

    match = re.search(r"-(\d+)\.md$", display_name or "")
    return match.group(1) if match else None


def generate_display_name(article: dict) -> str:
    """Generate a Markdown-style display name for a Zendesk article."""

    title = article.get("title") or article.get("name") or "article"
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")

    return f"{slug}-{article['id']}.md"


def get_content_hash(content: str) -> str:
    """Generate SHA-256 hash for article content."""

    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def get_document_hash(document) -> str | None:
    """Read content hash from Gemini document metadata."""

    for metadata in document.custom_metadata or []:
        if metadata.key == "content_hash":
            return metadata.string_value

    return None


def wait_for_upload(client, operation) -> str:
    """Wait until Gemini finishes importing the document."""

    while not operation.done:
        time.sleep(5)
        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(f"Gemini upload failed: {operation.error}")

    response = operation.response
    document_name = response.document_name if response else None

    if not document_name:
        raise RuntimeError(
            "Upload completed but Gemini returned no document name."
        )

    return document_name


def delete_document(client, document_name: str) -> None:
    """Delete a document from the File Search Store."""

    client.file_search_stores.documents.delete(
        name=document_name,
        config={"force": True},
    )


def sync_article(
    client,
    article: dict,
    existing_document=None,
) -> str:
    """Synchronize one Zendesk article with Gemini."""

    store_id = os.getenv("AI_STORE_ID")

    if not store_id:
        raise ValueError("AI_STORE_ID is not configured.")

    article_id = str(article["id"])
    content = parse_article(article)
    content_hash = get_content_hash(content)

    if existing_document:
        existing_hash = get_document_hash(existing_document)

        if existing_hash == content_hash:
            return "skipped"

        status = "updated"
        display_name = existing_document.display_name
    else:
        status = "new"
        display_name = generate_display_name(article)

    # Delete old document before uploading the new version.
    if existing_document:
        delete_document(client, existing_document.name)

    file_obj = io.BytesIO(content.encode("utf-8"))

    operation = client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store_id,
        file=file_obj,
        config={
            "display_name": display_name,
            "mime_type": "text/markdown",
            "custom_metadata": [
                {
                    "key": "article_id",
                    "string_value": article_id,
                },
                {
                    "key": "content_hash",
                    "string_value": content_hash,
                },
            ],
        },
    )

    new_document_name = wait_for_upload(client, operation)

    return status


def sync_all_articles(
    zendesk_articles: list[dict],
    gemini_documents: list,
) -> dict[str, int]:
    """Compare and synchronize all Zendesk articles with Gemini."""

    counts = {
        "new": 0,
        "updated": 0,
        "skipped": 0,
        "failed": 0,
    }

    # Index Gemini documents by Zendesk article ID.
    document_map = {}

    for document in gemini_documents:
        article_id = extract_article_id(document.display_name)

        if article_id:
            document_map.setdefault(article_id, []).append(document)

    client = get_client()

    try:
        for article in zendesk_articles:
            article_id = str(article["id"])
            existing_documents = document_map.get(article_id, [])
            existing_document = existing_documents[0] if existing_documents else None

            # Remove duplicate documents.
            for duplicate in existing_documents[1:]:
                delete_document(client, duplicate.name)
                print(f"[DUPLICATE DELETED] {duplicate.display_name}")

            try:
                status = sync_article(
                    client=client,
                    article=article,
                    existing_document=existing_document,
                )

                counts[status] += 1
                print(f"[{status.upper()}] Article {article_id}")

            except Exception as error:
                counts["failed"] += 1
                print(f"[FAILED] Article {article_id}: {error}")

    finally:
        client.close()

    print(f"\nGemini sync summary: {counts}")

    if counts["failed"] > 0:
        raise RuntimeError(
            f"Gemini sync completed with {counts['failed']} failed articles."
        )

    return counts
