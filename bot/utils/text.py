def escape_md(text: str) -> str:
    """Escapes strings for Telegram's MarkdownV2 format."""
    if not isinstance(text, str):
        text = str(text)

    # Must escape backslash first to prevent escaping the escape characters!
    text = text.replace('\\', '\\\\')

    # List of characters that need escaping in MarkdownV2
    # '_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!'
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
