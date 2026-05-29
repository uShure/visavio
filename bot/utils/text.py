import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram MarkdownV2 format."""
    if not text:
        return ""
    # The backslash must be escaped first
    text = text.replace('\\', '\\\\')

    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
