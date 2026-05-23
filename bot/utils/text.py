def escape_md(text: str) -> str:
    """Escapes special characters for MarkdownV2."""
    text = str(text)
    # First escape backslash
    text = text.replace('\\', '\\\\')

    escape_chars = [
        '_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!'
    ]
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text
