"""Low-level HTML helpers. Every interpolated value goes through ``esc``."""
from __future__ import annotations

import html
import json
from typing import Any


def esc(value: Any) -> str:
    """HTML-escape any value, including quotes, for text or attributes."""
    return html.escape(str(value), quote=True)


def jsonld(data: dict[str, Any] | list[Any]) -> str:
    """Render a JSON-LD ``<script>`` block safe against ``</script>`` injection."""
    body = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{body}\n</script>'


def truncate(text: str, limit: int = 155) -> str:
    """Collapse whitespace and cut at a word boundary with an ellipsis."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(",.;: ") + "…"
