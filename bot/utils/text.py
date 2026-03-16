import re

def escape_md(text: str) -> str:
    """Escapes special characters for MarkdownV2."""
    if not text:
        return ""
    # Characters to escape: _ * [ ] ( ) ~ ` > # + - = | { } . ! \
    escape_chars = r"_*[]()~`>#+-=|{}.!\\"
    # Using regex to escape each character
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", str(text))
