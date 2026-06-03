def escape_md(text: str) -> str:
    """
    Escapes characters for MarkdownV2 formatting in Telegram.
    It specifically escapes backslashes first.
    """
    if not text:
        return text

    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # First escape backslashes so we don't double escape
    text = str(text).replace("\\", "\\\\")

    # Then escape the rest
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
