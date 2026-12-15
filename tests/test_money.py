"""金额转换的测试。"""

import pytest

from ledger.errors import LedgerError
from ledger.money import format_amount, parse_amount


class TestParseAmount:
    """parse_amount：把“元”的文本转成“分”的整数。"""

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("12.5", 1250),
            ("12.50", 1250),
            ("12", 1200),
            ("0.01", 1),
            ("0.1", 10),
            ("1200", 120000),
            ("0.10", 10),
        ],
    )
    def test_合法金额(self, text, expected):
        assert parse_amount(text) == expected

    @pytest.mark.parametrize(
        "text",
        [
            "0",
            "0.00",
            "0.0",
            "-1",
            "-0.01",
            "abc",
            "",
            "12.345",
            "1.234",
            "1,000",
            " 12.5 ",
            "1e3",
            "NaN",
            "Infinity",
            "12.",
            ".5",
            "+12.5",
        ],
    )
    def test_非法金额(self, text):
        with pytest.raises(LedgerError):
            parse_amount(text)


class TestFormatAmount:
    """format_amount：把“分”的整数转成两位小数的“元”文本。"""

    @pytest.mark.parametrize(
        ("cents", "expected"),
        [
            (1250, "12.50"),
            (1, "0.01"),
            (0, "0.00"),
            (10, "0.10"),
            (120000, "1200.00"),
        ],
    )
    def test_格式化(self, cents, expected):
        assert format_amount(cents) == expected
