def escape_md(text: str) -> str:
    """
    Escapes special characters for Telegram MarkdownV2 format.
    Must escape backslashes ('\\') first.
    """
    if not text:
        return ""
    text = str(text)

    # In MarkdownV2, any character with code between 1 and 126 can be escaped with '\'
    # Telegram specifically asks to escape these characters:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # Always escape backslash first
    text = text.replace("\\", "\\\\")

    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
