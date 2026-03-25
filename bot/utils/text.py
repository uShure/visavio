def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram MarkdownV2 parse mode.
    Must escape '\\' first to avoid escaping already escaped characters.
    """
    if not text:
        return text

    # Escape backslash first
    text = str(text).replace('\\', '\\\\')

    # List of characters to escape (excluding backslash)
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
