import re

def escape_md(text: str) -> str:
    """
    Escapes characters for MarkdownV2 in Telegram.
    It specifically escapes backslashes ('\\') first to prevent invalid escape sequences.
    """
    if not text:
        return ""

    # Must escape backslash first
    text = text.replace('\\', '\\\\')

    # Other special characters in MarkdownV2
    # '_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!'
    escape_chars = r"_*[]()~`>#+-=|{}.!"

    for char in escape_chars:
        text = text.replace(char, f"\\{char}")

    return text
