import re

def escape_md(text: str) -> str:
    """
    Escapes characters for Telegram's MarkdownV2 format.
    Specifically escapes backslashes first to prevent invalid escape sequences.
    """
    if not text:
        return text

    text = str(text)

    # First escape backslashes
    text = text.replace('\\', '\\\\')

    # Then escape the rest of the characters
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', text)
