import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram MarkdownV2."""
    if not isinstance(text, str):
        text = str(text)
    # The backslash '\' must be escaped first
    # Otherwise, it will escape the newly added escape characters
    text = text.replace('\\', '\\\\')

    # Telegram MarkdownV2 characters to escape
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
