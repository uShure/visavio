def escape_md(text: str) -> str:
    """
    Escapes special characters for Telegram MarkdownV2 format.
    First escapes backslash, then other characters.
    """
    if not text:
        return ""

    text = str(text)

    # In MarkdownV2, these characters must be escaped:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    # And of course \ must be escaped first.

    # First escape backslash to avoid double escaping
    text = text.replace('\\', '\\\\')

    # Escape other special characters
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in special_chars:
        text = text.replace(char, f'\\{char}')

    return text
