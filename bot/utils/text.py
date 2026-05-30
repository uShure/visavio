def escape_md(text: str | None) -> str:
    """Escapes characters for MarkdownV2."""
    if not text:
        return ""

    # Needs to escape '\' first
    escape_chars = r"\_*[]()~`>#+-=|{}.!"
    res = text
    for char in escape_chars:
        res = res.replace(char, f"\\{char}")
    return res
