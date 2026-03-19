import asyncio
from bot.utils.text import escape_md

def test_escape():
    # test backslash first
    assert escape_md(r"test\slash") == r"test\\slash"

    # test other chars
    test_str = "user_name! (id) - [vip] . ~"
    expected = r"user\_name\! \(id\) \- \[vip\] \. \~"
    assert escape_md(test_str) == expected

    # test mixed
    assert escape_md(r"user\_name!") == r"user\\\_name\!"

    print("All tests passed!")

if __name__ == "__main__":
    test_escape()
