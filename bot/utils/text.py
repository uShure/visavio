def escape_md(text: str | None) -> str:
    if text is None:
        return ""
    text = str(text)
    # First escape backslashes
    text = text.replace("\\", "\\\\")
    # Then escape everything else
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")
    return text
