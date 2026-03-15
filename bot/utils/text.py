import re

def escape_md(text: str) -> str:
    """Escapes markdown V2 special characters."""
    if not text:
        return ""
    # Characters to escape in MarkdownV2
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", str(text))
