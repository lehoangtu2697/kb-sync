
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

    with STATE_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            state,
            file,
            ensure_ascii=False,
            indent=2,
        )

def get_article_status(
    article_id: str,
    content: str,
    state: dict[str, Any],
) -> str:
    """Determine whether an article is new, updated, or unchanged."""

    current_hash = calculate_hash(content)
    previous = state.get(article_id)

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
    state: dict[str, Any],
) -> dict[str, Any]:
    """Update article state after a successful upload."""

    state[article_id] = {
        "content_hash": calculate_hash(content),
        "updated_at": updated_at,
        "filename": filename,
        "url": url,
    }

    return state
