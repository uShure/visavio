from bot.utils.text import escape_md

def test_escape():
    tests = [
        ("Hello World!", "Hello World\\!"),
        ("Price is 10.50", "Price is 10\\.50"),
        ("123-456", "123\\-456"),
        ("*Bold*", "\\*Bold\\*"),
        ("[Link](url)", "\\[Link\\]\\(url\\)"),
        ("Test \\ backslash", "Test \\\\ backslash"),
    ]
    for original, expected in tests:
        result = escape_md(original)
        assert result == expected, f"Failed on {original}: expected {expected}, got {result}"
    print("All escape_md tests passed!")

test_escape()
