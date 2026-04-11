def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2 format."""
    if not text:
        return ""

    # Must escape backslash first!
    text = str(text).replace('\\', '\\\\')

    # The list of characters to escape in MarkdownV2
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
