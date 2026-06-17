import re

def escape_md(text: str) -> str:
    """Escapes special characters for Telegram MarkdownV2."""
    if text is None:
        return ""
    # We must escape the backslash first
    text = str(text)
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # Using regex to escape all characters
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text.replace("\\", "\\\\"))
