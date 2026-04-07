import re

def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram MarkdownV2 parse mode.
    Strictly escapes backslashes first, then other special characters.
    """
    if not text:
        return ""

    text = str(text)

    # Must escape backslash first to prevent escaping the escape character
    text = text.replace('\\', '\\\\')

    # Other special characters for MarkdownV2
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
