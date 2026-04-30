def escape_md(text: str) -> str:
    """Escapes MarkdownV2 characters."""
    if not isinstance(text, str):
        text = str(text)
    # Important: Escape backslash first!
    text = text.replace('\\', '\\\\')

    # Other markdown chars to escape
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
