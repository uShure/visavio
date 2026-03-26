def escape_md(text: str | None) -> str:
    """Escapes strings for Telegram's MarkdownV2 format."""
    if not text:
        return ""

    # We must escape '\' first, otherwise we double escape our newly added backslashes
    text = str(text).replace("\\", "\\\\")

    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
