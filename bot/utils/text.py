import re

def escape_md(text: str) -> str:
    """Escapes strings for Telegram MarkdownV2 format."""
    if not isinstance(text, str):
        text = str(text)
    # Characters to escape: _ * [ ] ( ) ~ ` > # + - = | { } . !
    # First escape backslash to avoid double escaping
    text = text.replace('\\', '\\\\')
    # Escape other characters
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
