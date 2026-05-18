def escape_md(text: str) -> str:
    """Escapes MarkdownV2 characters."""
    if not text:
        return text

    escape_chars = r'_*[]()~`>#+-=|{}.!'
    text = str(text)

    # Escape backslash first to prevent escaping the escape characters
    text = text.replace('\\', '\\\\')

    for char in escape_chars:
        text = text.replace(char, f'\\{char}')

    return text
