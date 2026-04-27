import re

def escape_md(text: str) -> str:
    """
    Escapes MarkdownV2 characters in a string.
    Specifically escapes '\' first to prevent double escaping.
    """
    if not text:
        return ""

    text = str(text)

    # Must escape backslash first
    text = text.replace('\\', '\\\\')

    # List of all reserved characters in MarkdownV2:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
