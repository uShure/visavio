import re

def escape_md(text: str) -> str:
    """Escapes strings for Telegram's MarkdownV2 format."""
    # First escape backslash to avoid double escaping
    text = str(text)
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # We must escape '\' first
    text = text.replace('\\', '\\\\')

    # Escape all other reserved characters
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
