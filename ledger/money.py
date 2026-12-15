"""金额在“元”的文本和“分”的整数之间转换。"""

import re

from .errors import LedgerError

# 只接受非负的十进制数字：可以有两位以内的小数，不带正负号、空格和指数。
_AMOUNT_PATTERN = re.compile(r"^\d+(?:\.\d{1,2})?$")


def parse_amount(text: str) -> int:
    """把“元”的文本解析成“分”的整数，非法输入抛 LedgerError。"""
    if not isinstance(text, str) or not _AMOUNT_PATTERN.fullmatch(text):
        raise LedgerError(f"金额格式不对：{text!r}，应为大于 0、最多两位小数的数字")

    whole, _, fraction = text.partition(".")
    cents = int(whole) * 100 + int(fraction.ljust(2, "0"))
    if cents <= 0:
        raise LedgerError(f"金额必须大于 0：{text}")
    return cents


def format_amount(cents: int) -> str:
    """把“分”的整数格式化成两位小数的“元”文本，如 1250 -> "12.50"。"""
    return f"{cents // 100}.{cents % 100:02d}"
