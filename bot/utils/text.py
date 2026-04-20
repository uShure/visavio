import re

def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2."""
    if not text:
        return ""
    # We must escape '\' first, then other special characters.
    # The special characters for MarkdownV2 are: _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    # Replace '\' first
    text = text.replace('\\', '\\\\')
    # Replace the rest
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
