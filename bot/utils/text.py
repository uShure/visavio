def escape_md(text: str) -> str:
    """Escapes strings for Telegram's MarkdownV2 format."""
    if not text:
        return text

    text = str(text)

    # Must escape backslash first!
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    # Escape backslash
    text = text.replace('\\', '\\\\')

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
