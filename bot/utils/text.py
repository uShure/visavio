def escape_md(text: str | None) -> str:
    """Escapes strings for MarkdownV2 parse_mode in Telegram."""
    if not text:
        return ""
    # These characters need escaping:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # First, escape backslash itself so we don't double escape
    text = str(text).replace("\\", "\\\\")

    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
