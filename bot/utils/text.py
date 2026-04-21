import re

def escape_md(text: str) -> str:
    """
    Escapes special characters for Telegram's MarkdownV2.
    It specifically escapes backslashes ('\\') first to prevent invalid escape sequences.
    """
    if not text:
        return ""

    # Escape backslash first to avoid escaping already escaped characters
    text = text.replace('\\', '\\\\')

    # List of characters to escape for MarkdownV2
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
