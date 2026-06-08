import re

def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2."""
    if not text:
        return ""
    # First escape backslashes to avoid double escaping
    text = str(text).replace('\\', '\\\\')
    # Then escape the rest of the characters
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
