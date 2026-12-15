"""统计计算的测试。"""

from ledger.stats import sum_by_category, sum_by_month


def _record(date, category, amount_cents, note="记录"):
    return {
        "id": 1,
        "date": date,
        "category": category,
        "amount_cents": amount_cents,
        "note": note,
    }


class TestSumByMonth:
    """sum_by_month：统计某个月的笔数和合计金额（分）。"""

    def test_没有记录时返回零(self):
        assert sum_by_month([], "2026-12") == (0, 0)

    def test_返回笔数和合计金额(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-12-02", "学习", 4500, "教材"),
        ]

        assert sum_by_month(records, "2026-12") == (2, 5750)

    def test_只统计指定月份(self):
        records = [
            _record("2026-11-30", "餐饮", 800, "奶茶"),
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2027-01-02", "学习", 2000, "课本"),
        ]

        assert sum_by_month(records, "2026-12") == (1, 1250)

    def test_该月没有记录时返回零(self):
        records = [_record("2026-11-30", "餐饮", 800, "奶茶")]

        assert sum_by_month(records, "2026-12") == (0, 0)

    def test_同一天的多笔也累加(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-12-01", "餐饮", 1200, "晚饭"),
        ]

        assert sum_by_month(records, "2026-12") == (2, 2450)

    def test_不修改传入的记录(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-11-30", "餐饮", 800, "奶茶"),
        ]
        before = [dict(record) for record in records]

        sum_by_month(records, "2026-12")

        assert records == before


class TestSumByCategory:
    """sum_by_category：按分类汇总某个月的金额（分），按金额从大到小排列。"""

    def test_没有记录时返回空字典(self):
        assert sum_by_category([], "2026-12") == {}

    def test_该月没有记录时返回空字典(self):
        records = [_record("2026-11-30", "餐饮", 800, "奶茶")]

        assert sum_by_category(records, "2026-12") == {}

    def test_汇总每个分类的金额(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-12-02", "学习", 4500, "教材"),
            _record("2026-12-03", "餐饮", 1200, "晚饭"),
        ]

        assert sum_by_category(records, "2026-12") == {"学习": 4500, "餐饮": 2450}

    def test_只统计指定月份(self):
        records = [
            _record("2026-11-30", "餐饮", 800, "奶茶"),
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2027-01-02", "学习", 2000, "课本"),
        ]

        assert sum_by_category(records, "2026-12") == {"餐饮": 1250}

    def test_按金额从大到小排列(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-12-02", "学习", 4500, "教材"),
            _record("2026-12-03", "交通", 300, "公交"),
        ]

        assert list(sum_by_category(records, "2026-12").items()) == [
            ("学习", 4500),
            ("餐饮", 1250),
            ("交通", 300),
        ]

    def test_金额相同时按分类名排序(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-12-02", "交通", 1250, "公交"),
        ]

        # "交通" 的码位比 "餐饮" 小，金额相同时排在前面。
        assert list(sum_by_category(records, "2026-12").items()) == [
            ("交通", 1250),
            ("餐饮", 1250),
        ]

    def test_不修改传入的记录(self):
        records = [
            _record("2026-12-01", "餐饮", 1250, "午饭"),
            _record("2026-11-30", "餐饮", 800, "奶茶"),
        ]
        before = [dict(record) for record in records]

        sum_by_category(records, "2026-12")

        assert records == before
