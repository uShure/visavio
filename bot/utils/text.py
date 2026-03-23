def escape_md(text: str | None) -> str:
    """Escapes markdown characters for Telegram's MarkdownV2 parse_mode."""
    if text is None:
        return ""
    text = str(text)
    # The backslash must be escaped first
    text = text.replace('\\', '\\\\')

    # Characters that need to be escaped in MarkdownV2:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
