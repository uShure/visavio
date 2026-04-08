import re

def escape_md(text: str | None) -> str:
    """
    Escapes characters for Telegram MarkdownV2 to prevent parse errors.
    It specifically escapes backslashes first.
    """
    if text is None:
        return ""
    # Characters that need escaping in MarkdownV2:
    # _ * [ ] ( ) ~ ` > # + - = | { } . !

    # First, escape backslashes
    text = text.replace("\\", "\\\\")

    # List of all special chars defined by Telegram API for MarkdownV2
    special_chars = r"_*[]()~`>#+-=|{}.!"

    # We use a simple regex to replace them by prepending a backslash
    for char in special_chars:
        text = text.replace(char, f"\\{char}")

    return text
