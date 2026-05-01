import re

def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2."""
    if not text:
        return ""
    # First escape backslash to prevent issues, then all other special chars.
    escape_chars = r"\_*[]()~`>#+-=|{}.!"
    # Using regex for reliable escaping
    # Need to handle backslashes carefully
    text = str(text).replace('\\', '\\\\')
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
