import re

def escape_md(text: str) -> str:
    """
    Escapes MarkdownV2 characters in a string to prevent formatting errors.
    Escapes backslash first to prevent escaping the escapes.
    """
    if not text:
        return ""

    # In MarkdownV2, these characters must be escaped:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # First, escape backslashes
    text = text.replace("\\", "\\\\")

    # Then escape the rest
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)