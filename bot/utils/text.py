import re

def escape_md(text: str) -> str:
    """Escapes markdown characters for MarkdownV2."""
    if not text:
        return text

    # First escape backslashes
    text = text.replace('\\', '\\\\')

    # Characters that need escaping in MarkdownV2: _ * [ ] ( ) ~ ` > # + - = | { } . !
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)
