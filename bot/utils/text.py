import re

def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram's MarkdownV2 to avoid parse errors.
    """
    if not isinstance(text, str):
        text = str(text)

    # Escape backslash first
    text = text.replace('\\', '\\\\')

    # List of characters that need escaping in MarkdownV2
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
