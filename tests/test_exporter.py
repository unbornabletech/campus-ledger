"""导出 CSV 的测试。"""

import csv

import pytest

from ledger.errors import LedgerError
from ledger.exporter import export_csv


def _read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def _record(record_id, date, category, amount_cents, note):
    return {
        "id": record_id,
        "date": date,
        "category": category,
        "amount_cents": amount_cents,
        "note": note,
    }


class TestExportCsv:
    """export_csv：把记录写成 CSV 文件。"""

    def test_表头和列顺序(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [_record(1, "2026-12-01", "餐饮", 1250, "午饭")]

        export_csv(records, str(path))

        rows = _read_rows(path)
        assert rows[0] == ["日期", "分类", "金额(元)", "说明"]
        assert rows[1] == ["2026-12-01", "餐饮", "12.50", "午饭"]

    def test_返回写入条数(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [
            _record(1, "2026-12-01", "餐饮", 1250, "午饭"),
            _record(2, "2026-12-02", "学习", 4500, "教材"),
        ]

        assert export_csv(records, str(path)) == 2

    def test_按日期从旧到新排序(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [
            _record(1, "2026-12-03", "学习", 4500, "教材"),
            _record(2, "2026-11-30", "餐饮", 800, "奶茶"),
            _record(3, "2026-12-01", "餐饮", 1250, "午饭"),
        ]

        export_csv(records, str(path))

        dates = [row[0] for row in _read_rows(path)[1:]]
        assert dates == ["2026-11-30", "2026-12-01", "2026-12-03"]

    def test_同一天按id升序(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [
            _record(2, "2026-12-01", "餐饮", 1200, "晚饭"),
            _record(1, "2026-12-01", "餐饮", 1250, "午饭"),
        ]

        export_csv(records, str(path))

        notes = [row[3] for row in _read_rows(path)[1:]]
        assert notes == ["午饭", "晚饭"]

    def test_金额格式化为两位小数(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [
            _record(1, "2026-12-01", "餐饮", 800, "奶茶"),
            _record(2, "2026-12-02", "学习", 4550, "教材"),
        ]

        export_csv(records, str(path))

        amounts = [row[2] for row in _read_rows(path)[1:]]
        assert amounts == ["8.00", "45.50"]

    def test_使用带BOM的UTF8编码(self, tmp_path):
        path = tmp_path / "out.csv"
        records = [_record(1, "2026-12-01", "餐饮", 1250, "午饭")]

        export_csv(records, str(path))

        assert path.read_bytes().startswith(b"\xef\xbb\xbf")

    def test_目标文件已存在时覆盖(self, tmp_path):
        path = tmp_path / "out.csv"
        path.write_text("旧内容\n第二行\n", encoding="utf-8")
        records = [_record(1, "2026-12-01", "餐饮", 1250, "午饭")]

        export_csv(records, str(path))

        rows = _read_rows(path)
        assert len(rows) == 2
        assert rows[0] == ["日期", "分类", "金额(元)", "说明"]

    def test_没有记录时只写表头(self, tmp_path):
        path = tmp_path / "out.csv"

        count = export_csv([], str(path))

        assert count == 0
        assert _read_rows(path) == [["日期", "分类", "金额(元)", "说明"]]

    def test_写文件失败时抛LedgerError(self, tmp_path):
        dir_path = tmp_path / "一个目录"
        dir_path.mkdir()
        records = [_record(1, "2026-12-01", "餐饮", 1250, "午饭")]

        with pytest.raises(LedgerError):
            export_csv(records, str(dir_path))
