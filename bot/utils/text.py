import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram's MarkdownV2.
    It specifically escapes backslashes first to prevent invalid escape sequences.
    """
    if not text:
        return ""
    # We must escape '\' first, so we don't accidentally escape our own escape characters
    text = str(text)
    escape_chars = r"\_*[]()~`>#+-=|{}.!"
    # Replace '\' with '\\'
    text = text.replace('\\', '\\\\')
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
