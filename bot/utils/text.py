def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2."""
    if not text:
        return ""
    # Specifically escape backslash first, then the rest
    chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    escaped_text = text.replace('\\', '\\\\')
    for char in chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text
