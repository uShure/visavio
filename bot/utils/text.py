import re

def escape_md(text: str) -> str:
    """Escapes string for Telegram MarkdownV2."""
    if not text:
        return ""
    text = str(text)
    # Important: Backslash must be escaped first
    text = text.replace("\\", "\\\\")
    # Escape other MarkdownV2 special characters
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")
    return text
