import re

def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram MarkdownV2.
    Backslashes must be escaped first, followed by other special characters.
    """
    if not text:
        return text

    # First, escape backslashes to avoid double escaping later
    text = text.replace('\\', '\\\\')

    # List of all special characters in MarkdownV2 that need escaping
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    # Escape the remaining special characters
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', text)
