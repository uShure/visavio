def escape_md(text: str | None) -> str:
    """Escapes markdown characters to avoid Python SyntaxWarnings and Telegram parse errors."""
    if text is None:
        return ""

    # Must escape backslash first to prevent escaping the escape characters
    text = str(text).replace("\\", "\\\\")

    escape_chars = [
        "_", "*", "[", "]", "(", ")", "~", "`", ">", "#", "+", "-", "=", "|", "{", "}", ".", "!"
    ]

    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
