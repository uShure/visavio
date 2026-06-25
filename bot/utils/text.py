def escape_md(text: str) -> str:
    """Escapes markdown characters for MarkdownV2."""
    if not text:
        return ""
    # Always escape '\' first
    text = str(text).replace('\\', '\\\\')
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
