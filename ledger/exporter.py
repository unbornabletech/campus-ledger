"""导出 CSV。"""

import csv

from .errors import LedgerError
from .money import format_amount

_HEADER = ["日期", "分类", "金额(元)", "说明"]


def export_csv(records: list[dict], path: str) -> int:
    """把记录按日期从旧到新（同一天按 id 升序）写入 CSV，返回写入条数。"""
    ordered = sorted(records, key=lambda record: (record["date"], record["id"]))
    try:
        with open(path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(_HEADER)
            for record in ordered:
                writer.writerow(
                    [
                        record["date"],
                        record["category"],
                        format_amount(record["amount_cents"]),
                        record["note"],
                    ]
                )
    except OSError as exc:
        raise LedgerError(f"无法写入文件：{path}") from exc
    return len(ordered)
