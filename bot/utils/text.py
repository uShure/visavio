import re

def escape_md(text: str) -> str:
    """
    Escapes text for Telegram MarkdownV2 format.
    Replaces all reserved characters with their backslash-escaped versions.
    Specifically handles the backslash first to avoid double-escaping.
    """
    if not isinstance(text, str):
        text = str(text)

    # Character list according to Telegram API documentation:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    # First, escape backslashes
    text = text.replace("\\", "\\\\")

    # Then escape the rest
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
