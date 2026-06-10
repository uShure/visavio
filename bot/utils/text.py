import re

def escape_md(text: str | int | float) -> str:
    """Escapes special characters for Telegram MarkdownV2."""
    if text is None:
        return ""

    text = str(text)
    # The backslash must be escaped first, so it doesn't escape other escapes
    text = text.replace('\\', '\\\\')

    # List of characters that need to be escaped in MarkdownV2
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
