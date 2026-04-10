import re

def escape_md(text: str) -> str:
    """
    Escapes special characters for Telegram's MarkdownV2.
    It specifically escapes backslashes ('\\') first to prevent invalid escape sequences,
    as required by the memory context.
    """
    if not isinstance(text, str):
        text = str(text)

    # Escape backslash first to avoid escaping already escaped characters
    text = text.replace('\\', '\\\\')

    # List of all special characters in MarkdownV2, except backslash which is handled above
    special_chars = [
        '_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!'
    ]

    for char in special_chars:
        text = text.replace(char, f"\\{char}")

    return text
