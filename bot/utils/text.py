def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram MarkdownV2."""
    if not text:
        return text

    # Escape backslash first to prevent invalid escape sequences
    text = text.replace("\\", "\\\\")

    # Escape other markdown characters
    chars_to_escape = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in chars_to_escape:
        text = text.replace(char, f"\\{char}")

    return text
