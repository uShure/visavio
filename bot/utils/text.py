def escape_md(text: str | None) -> str:
    """Escapes special characters for Telegram MarkdownV2."""
    if text is None:
        return ""

    text = str(text)

    # Must escape backslash first to avoid escaping already escaped characters
    text = text.replace('\\', '\\\\')

    # List of characters to escape for MarkdownV2
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
