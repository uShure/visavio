import re

def escape_md(text: str) -> str:
    """Escapes markdown characters in text to prevent parsing errors in Telegram MarkdownV2."""
    if not text:
        return ""
    # Specifically escape backslashes first to prevent invalid escape sequences
    text = str(text).replace('\\', '\\\\')

    # List of all special characters in MarkdownV2
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # Escape them
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
