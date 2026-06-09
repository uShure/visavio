import re

def escape_md(text: str) -> str:
    """
    Escapes special characters for Telegram's MarkdownV2 format.
    Escapes backslash first, then other special characters.
    """
    if not isinstance(text, str):
        text = str(text)
    # First escape backslash, then all other special characters
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    # Escape backslash first to prevent escaping an already escaped character
    text = text.replace('\\', '\\\\')
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text