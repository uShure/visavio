import re

def escape_md(text: str | None) -> str:
    """Escapes special characters for Telegram MarkdownV2 format."""
    if not text:
        return ""
    # We must escape '\' first to avoid escaping already escaped characters
    return re.sub(r"([_*\[\]()~`>#+\-=|{}.!\\])", r"\\\1", text)
