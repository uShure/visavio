def escape_md(text: str | None) -> str:
    """Escapes special characters for Telegram MarkdownV2."""
    if text is None:
        return ""
    text = str(text)
    # The backslash '\' must be escaped first
    special_chars = [
        "\\", "_", "*", "[", "]", "(", ")", "~", "`", ">",
        "#", "+", "-", "=", "|", "{", "}", ".", "!"
    ]
    for char in special_chars:
        text = text.replace(char, f"\\{char}")
    return text
