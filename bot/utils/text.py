def escape_md(text: str | None) -> str:
    """Escapes MarkdownV2 characters in a string."""
    if text is None:
        return ""

    # Must escape backslash first to prevent escaping the escapes
    escaped = text.replace('\\', '\\\\')

    chars_to_escape = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in chars_to_escape:
        escaped = escaped.replace(char, f'\\{char}')

    return escaped
