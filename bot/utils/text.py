import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram MarkdownV2."""
    if not text:
        return text
    # First escape backslash, then escape all other special chars
    # Special characters: _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    # First escape '\' so we don't double escape later
    text = text.replace('\\', '\\\\')
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
