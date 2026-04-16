import re

def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram MarkdownV2 parse mode.
    Backslashes must be escaped first.
    """
    if not text:
        return text

    text = str(text)
    # Escape backslash first
    text = text.replace('\\', '\\\\')

    # Characters that need escaping in MarkdownV2:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
