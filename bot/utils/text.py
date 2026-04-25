def escape_md(text: str | None) -> str:
    """Escapes MarkdownV2 characters in dynamic text."""
    if text is None:
        return ""

    # Escape backslash first to avoid double escaping
    text = str(text).replace('\\', '\\\\')

    # MarkdownV2 reserved characters
    reserved_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in reserved_chars:
        text = text.replace(char, f'\\{char}')

    return text
