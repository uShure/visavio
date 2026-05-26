def escape_md(text: str) -> str:
    """Escapes markdown characters for Telegram MarkdownV2 format."""
    if not text:
        return ""
    # Backslash must be escaped first
    escaped_chars = r"\_*[]()~`>#+-=|{}.!"
    res = text.replace('\\', '\\\\')
    for char in escaped_chars:
        if char != '\\':
            res = res.replace(char, f"\\{char}")
    return res
