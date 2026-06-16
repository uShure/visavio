def escape_md(text: str) -> str:
    """Escapes markdown characters for MarkdownV2 formatting."""
    if not isinstance(text, str):
        text = str(text)
    # The backslash must be escaped first
    chars_to_escape = [
        '\\', '_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!'
    ]
    for char in chars_to_escape:
        text = text.replace(char, f"\\{char}")
    return text
