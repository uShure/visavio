def escape_md(text: str) -> str:
    """Escapes markdown V2 characters."""
    if not text:
        return ""
    # We must escape '\' first, otherwise we double-escape things
    text = str(text)
    special_chars = r"_*[]()~`>#+-=|{}.!"

    escaped = ""
    for char in text:
        if char in special_chars or char == '\\':
            escaped += "\\" + char
        else:
            escaped += char

    return escaped
