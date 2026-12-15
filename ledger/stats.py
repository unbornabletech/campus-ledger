"""统计计算，纯函数，不碰数据库。"""


def sum_by_month(records: list[dict], month: str) -> tuple[int, int]:
    """统计某个月的记录，返回 (笔数, 合计金额分)。

    month 是 YYYY-MM 格式；只比较日期文本的前 7 位。
    """
    matched = [record for record in records if record["date"][:7] == month]
    return len(matched), sum(record["amount_cents"] for record in matched)


def sum_by_category(records: list[dict], month: str) -> dict[str, int]:
    """按分类汇总某个月的金额（分），按金额从大到小排列。

    金额相同时按分类名从小到大排列；该月没有记录时返回空字典。
    """
    totals: dict[str, int] = {}
    for record in records:
        if record["date"][:7] != month:
            continue
        category = record["category"]
        totals[category] = totals.get(category, 0) + record["amount_cents"]
    return dict(sorted(totals.items(), key=lambda item: (-item[1], item[0])))
