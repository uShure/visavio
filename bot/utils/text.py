def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram MarkdownV2 to prevent parse errors.
    Must escape '\\' first.
    """
    if text is None:
        return ""

    # Characters to escape in MarkdownV2:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    # We must escape \ first so we don't double escape.

    text = str(text)

    # Escape backslash first
    text = text.replace('\\', '\\\\')

    # List of all other markdown characters to escape
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
