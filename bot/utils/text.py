import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for MarkdownV2."""
    if not text:
        return ""
    text = str(text)
    # The backslash must be escaped first
    text = text.replace("\\", "\\\\")
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    for char in escape_chars:
        text = text.replace(char, f"\\{char}")
    return text
