import re

def escape_md(text: str | None) -> str:
    """Escapes markdown characters to avoid MarkdownV2 errors in Aiogram."""
    if text is None:
        return ""
    # We must escape the backslash first
    text = text.replace("\\", "\\\\")
    # All special MarkdownV2 characters
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")
    return text
