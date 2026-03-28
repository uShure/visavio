import re

def escape_md(text: str) -> str:
    """Escapes markdown v2 special characters."""
    if not text:
        return ""

    # Escape characters: _ * [ ] ( ) ~ ` > # + - = | { } . !
    # Escape backslash first to prevent escaping our own escapes
    text = str(text).replace('\\', '\\\\')

    special_chars = r"_*[]()~`>#+-=|{}.!"

    for char in special_chars:
        text = text.replace(char, f"\\{char}")

    return text
