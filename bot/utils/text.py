def escape_md(text: str) -> str:
    """
    Escapes characters reserved in MarkdownV2 to prevent parse errors.
    According to Telegram API documentation for MarkdownV2, the following characters must be escaped:
    _ * [ ] ( ) ~ ` > # + - = | { } . !
    And backslash \\ itself.
    Backslash must be escaped first.
    """
    if not isinstance(text, str):
        text = str(text)

    # Backslash must be escaped first
    text = text.replace('\\', '\\\\')

    # List of other reserved characters in MarkdownV2
    reserved_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

    for char in reserved_chars:
        text = text.replace(char, f'\\{char}')

    return text
