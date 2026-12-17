
import hashlib
import json
from pathlib import Path
from typing import Any


STATE_FILE = Path("storage/state.json")


def calculate_hash(content: str) -> str:
    """Generate SHA-256 hash for article content."""

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def load_state() -> dict[str, Any]:
    """Load previously saved article states."""

    if not STATE_FILE.exists():
        return {}

    with STATE_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_state(state: dict[str, Any]) -> None:
    """Persist article states as JSON."""

    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = STATE_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(
            state,
            file,
            ensure_ascii=False,
            indent=2,
        )

    temp_file.replace(STATE_FILE)


def get_article_status(
    article_id: str,
    content: str,
    state: dict[str, Any],
) -> str:
    """Determine whether an article is new, updated, or unchanged."""

    current_hash = calculate_hash(content)
    previous = state.get(str(article_id))

    if previous is None:
        return "new"

    if previous.get("content_hash") != current_hash:
        return "updated"

    return "unchanged"


def mark_article_uploaded(
    article_id: str,
    content: str,
    updated_at: str,
    filename: str,
    url: str,
    document_name: str,
    state: dict[str, Any],
) -> dict[str, Any]:
    """Save the new document after a successful Gemini upload."""

    article_id = str(article_id)
    previous = state.get(article_id, {})

    previous_document = previous.get("document_name")

    state[article_id] = {
        "content_hash": calculate_hash(content),
        "updated_at": updated_at,
        "filename": filename,
        "url": url,
        "document_name": document_name,
        "pending_delete_document_name": (
            previous_document
            if previous_document and previous_document != document_name
            else None
        ),
    }

    return state


def clear_pending_delete(
    article_id: str,
    state: dict[str, Any],
) -> dict[str, Any]:
    """Clear the old document reference after successful deletion."""

    article = state.get(str(article_id))

    if article:
        article["pending_delete_document_name"] = None

    return state
