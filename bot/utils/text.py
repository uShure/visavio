import re

def escape_md(text: str) -> str:
    """Escapes special characters for Telegram MarkdownV2."""
    if not text:
        return ""
    # Specifically escape backslashes first, then other required characters
    text = str(text)
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    text = text.replace("\\", "\\\\")
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")
    return text
