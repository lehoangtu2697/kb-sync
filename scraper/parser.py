
from typing import Any

from bs4 import BeautifulSoup, NavigableString
from markdownify import markdownify


def parse_article(article: dict[str, Any]) -> str:
    """Convert a Zendesk article into clean Markdown."""

    title = article.get("title", "").strip()
    body = article.get("body") or ""

    if not title:
        raise ValueError("Article title is missing.")

    if not body.strip():
        raise ValueError(f"Article body is empty: {title}")

    soup = BeautifulSoup(body, "html.parser")

    # Remove non-content elements.
    for element in soup(["script", "style"]):
        element.decompose()

    # Preserve named anchors used by the table of contents.
    anchor_placeholders: dict[str, str] = {}

    for index, anchor in enumerate(soup.select("a[name]")):
        anchor_name = anchor.get("name")

        if not anchor_name:
            continue

        placeholder = f"ANCHORPLACEHOLDER{index}TOKEN"
        anchor_placeholders[placeholder] = (
            f'<a id="{anchor_name}"></a>'
        )

        anchor.replace_with(NavigableString(placeholder))

    # Convert HTML to Markdown.
    content = markdownify(
        str(soup),
        heading_style="ATX",
        bullets="-",
        strip=["script", "style"],
    )

    # Restore HTML anchors after Markdown conversion.
    for placeholder, anchor_html in anchor_placeholders.items():
        content = content.replace(placeholder, anchor_html)

    # Clean excessive blank lines.
    lines = [line.rstrip() for line in content.splitlines()]

    cleaned_lines: list[str] = []
    previous_blank = False

    for line in lines:
        is_blank = not line.strip()

        if is_blank and previous_blank:
            continue

        cleaned_lines.append(line)
        previous_blank = is_blank

    content = "\n".join(cleaned_lines).strip()

    # Build article metadata.
    article_url = article.get("html_url", "")
    updated_at = article.get("updated_at", "")

    return (
        f"# {title}\n\n"
        f"Article URL: {article_url}\n\n"
        f"Last Updated: {updated_at}\n\n"
        f"---\n\n"
        f"{content}\n"
    )
