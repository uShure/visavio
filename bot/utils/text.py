def escape_md(text: str) -> str:
    """Escapes markdown characters for MarkdownV2."""
    if not text:
        return text
    # First escape backslashes
    text = text.replace('\\', '\\\\')

    # Then escape all other special characters for MarkdownV2
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
