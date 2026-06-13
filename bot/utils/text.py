def escape_md(text: str) -> str:
    """Escapes markdown characters to prevent MarkdownV2 parse errors."""
    if not text:
        return ""
    # First escape backslash
    text = str(text).replace('\\', '\\\\')

    # Then escape other special characters for MarkdownV2
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
