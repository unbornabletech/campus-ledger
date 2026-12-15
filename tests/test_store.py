"""数据库读写的测试。"""

import sqlite3

from ledger.store import add_record, connect, list_all


def _add(conn, date, category, amount_cents, note):
    return add_record(conn, date, category, amount_cents, note)


class TestAddRecord:
    """add_record：插入一条记录并返回编号。"""

    def test_返回递增的编号(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            first = _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            second = _add(conn, "2026-12-02", "学习", 4500, "教材")
        finally:
            conn.close()

        assert first == 1
        assert second == 2

    def test_金额以分为单位存成整数(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            record_id = _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            row = conn.execute(
                "SELECT amount_cents FROM records WHERE id = ?", (record_id,)
            ).fetchone()
        finally:
            conn.close()

        assert row["amount_cents"] == 1250
        assert isinstance(row["amount_cents"], int)


class TestListAll:
    """list_all：按日期从新到旧查询记录。"""

    def test_没有记录时返回空列表(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            assert list_all(conn) == []
        finally:
            conn.close()

    def test_返回全部字段(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            records = list_all(conn)
        finally:
            conn.close()

        assert records == [
            {
                "id": 1,
                "date": "2026-12-01",
                "category": "餐饮",
                "amount_cents": 1250,
                "note": "午饭",
            }
        ]

    def test_按日期从新到旧排序(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            _add(conn, "2026-12-03", "学习", 4500, "教材")
            _add(conn, "2026-11-30", "餐饮", 800, "奶茶")
            dates = [record["date"] for record in list_all(conn)]
        finally:
            conn.close()

        assert dates == ["2026-12-03", "2026-12-01", "2026-11-30"]

    def test_同一天里后记的排在前面(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            _add(conn, "2026-12-01", "餐饮", 1200, "晚饭")
            notes = [record["note"] for record in list_all(conn)]
        finally:
            conn.close()

        assert notes == ["晚饭", "午饭"]

    def test_可以限制条数(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
            _add(conn, "2026-12-02", "餐饮", 1200, "晚饭")
            _add(conn, "2026-12-03", "学习", 4500, "教材")
            records = list_all(conn, limit=2)
        finally:
            conn.close()

        assert [record["note"] for record in records] == ["教材", "晚饭"]


class TestConnect:
    """connect：打开数据库并准备好表结构。"""

    def test_重复打开时数据还在(self, tmp_path):
        db_path = tmp_path / "test.db"

        conn = connect(db_path)
        try:
            _add(conn, "2026-12-01", "餐饮", 1250, "午饭")
        finally:
            conn.close()

        conn = connect(db_path)
        try:
            records = list_all(conn)
        finally:
            conn.close()

        assert len(records) == 1

    def test_重复打开不会重复建表(self, tmp_path):
        db_path = tmp_path / "test.db"

        connect(db_path).close()
        conn = connect(db_path)
        try:
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'records'"
            ).fetchone()
        finally:
            conn.close()

        assert row is not None

    def test_返回的行可以按列名访问(self, tmp_path):
        conn = connect(tmp_path / "test.db")
        try:
            assert conn.row_factory is sqlite3.Row
        finally:
            conn.close()
