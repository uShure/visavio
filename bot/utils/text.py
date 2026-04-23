def escape_md(text: str | None) -> str:
    """Escapes MarkdownV2 characters, handling backslash first."""
    if not text:
        return ""

    # Telegram MarkdownV2 special characters:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    # And we must escape \ first so we don't escape our own escape characters
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    escaped_text = str(text).replace("\\", "\\\\")
    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f"\\{char}")

    return escaped_text
