
import os
import re
import time
from pathlib import Path
from scraper.logger import get_scrape_logger
from dotenv import load_dotenv

from vector_store.client import get_client
from storage.state import (
    load_state,
    save_state,
    get_article_status,
    mark_article_uploaded,
    clear_pending_delete,
)


load_dotenv()

ARTICLES_DIR = Path("data/articles")


def extract_article_id(file_path: Path) -> str:
    """Extract the Zendesk article ID from its filename."""

    match = re.search(r"-(\d+)\.md$", file_path.name)

    if not match:
        raise ValueError(
            f"Cannot extract article ID from filename: {file_path.name}"
        )

    return match.group(1)


def extract_metadata(content: str) -> tuple[str, str]:
    """Extract article URL and last updated date from Markdown."""

    url_match = re.search(
        r"^Article URL:\s*(.+)$",
        content,
        re.MULTILINE,
    )

    updated_match = re.search(
        r"^Last Updated:\s*(.+)$",
        content,
        re.MULTILINE,
    )

    url = url_match.group(1).strip() if url_match else ""
    updated_at = updated_match.group(1).strip() if updated_match else ""

    return url, updated_at


def wait_for_upload(client, operation) -> str:
    """Wait until Gemini finishes importing the document."""

    while not operation.done:
        time.sleep(5)
        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(
            f"Gemini upload failed: {operation.error}"
        )

    response = operation.response
    document_name = response.document_name if response else None

    if not document_name:
        raise RuntimeError(
            "Upload completed but Gemini returned no document name."
        )

    return document_name


def delete_old_document(client, document_name: str) -> None:
    """Delete an old document from the File Search Store."""

    client.file_search_stores.documents.delete(
        name=document_name,
        config={"force": True},
    )


def sync_article(file_path: Path) -> str:
    """Upload only new or changed Markdown content."""

    store_id = os.getenv("AI_STORE_ID")

    if not store_id:
        raise ValueError("AI_STORE_ID is not configured.")

    article_id = extract_article_id(file_path)
    content = file_path.read_text(encoding="utf-8")

    url, updated_at = extract_metadata(content)

    state = load_state()
    status = get_article_status(article_id, content, state)

    client = get_client()

    # Retry deleting an old document if a previous run failed.
    previous = state.get(article_id, {})
    pending_delete = previous.get("pending_delete_document_name")

    if status == "unchanged":
        if pending_delete:
            delete_old_document(client, pending_delete)
            clear_pending_delete(article_id, state)
            save_state(state)

        return "skipped"

    # Upload new content before deleting the old document.
    operation = client.file_search_stores.upload_to_file_search_store(
        file=str(file_path),
        file_search_store_name=store_id,
        config={
            "display_name": file_path.name,
        },
    )

    document_name = wait_for_upload(client, operation)

    # Save the new document ID only after successful import.
    mark_article_uploaded(
        article_id=article_id,
        content=content,
        updated_at=updated_at,
        filename=file_path.name,
        url=url,
        document_name=document_name,
        state=state,
    )

    save_state(state)

    # Delete the previous document after the new version is saved.
    pending_delete = state[article_id].get(
        "pending_delete_document_name"
    )

    if pending_delete:
        delete_old_document(client, pending_delete)
        clear_pending_delete(article_id, state)
        save_state(state)

    return status



def sync_all_articles() -> dict[str, int]:
    """Synchronize all Markdown articles with Gemini."""

    logger = get_scrape_logger()

    counts = {
        "new": 0,
        "updated": 0,
        "skipped": 0,
        "failed": 0,
    }

    logger.info("Gemini sync started.")

    for file_path in sorted(ARTICLES_DIR.glob("*.md")):
        try:
            status = sync_article(file_path)
            counts[status] += 1

            message = f"[{status.upper()}] {file_path.name}"
            print(message)
            logger.info(message)

        except Exception as error:
            counts["failed"] += 1

            message = f"[FAILED] {file_path.name}: {error}"
            print(message)
            logger.error(message)

    summary = f"Gemini sync summary: {counts}"

    print(f"\n{summary}")
    logger.info(summary)

    if counts["failed"] > 0:
        raise RuntimeError(
            f"Gemini sync completed with {counts['failed']} failed articles."
        )

    logger.info("Gemini sync completed successfully.")

    return counts
