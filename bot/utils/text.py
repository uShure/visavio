def escape_md(text: str) -> str:
    """Escapes all required characters for Telegram MarkdownV2 format."""
    if text is None:
        return ""

    # We must treat the text as string
    text = str(text)

    # Required to escape in MarkdownV2. Note that '\' must be escaped first.
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    text = text.replace('\\', '\\\\')

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
