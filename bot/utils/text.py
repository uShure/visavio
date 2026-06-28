import re

def escape_md(text: str | None) -> str:
    """Escapes strings for Telegram MarkdownV2."""
    if text is None:
        return ""
    text = str(text)
    # Important: backslash must be escaped first
    # Otherwise we might escape the escapes
    # Telegram MarkdownV2 special chars: _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    text = text.replace('\\', '\\\\')
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
