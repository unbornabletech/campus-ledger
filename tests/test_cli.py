"""命令行接口的测试。"""

import csv
import datetime

import pytest

from ledger.cli import main
from ledger.store import connect, list_all


def _read_all(db_path):
    conn = connect(db_path)
    try:
        return list_all(conn)
    finally:
        conn.close()


class TestAdd:
    """add 命令：记一笔并打印结果。"""

    def test_成功时输出记录信息(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"

        code = main(
            ["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"]
        )

        assert code == 0
        assert capsys.readouterr().out == "已记录 #1：2026-12-01 餐饮 12.50 元 午饭\n"

    def test_成功时把记录写进数据库(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"

        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"])

        assert _read_all(db_path) == [
            {
                "id": 1,
                "date": "2026-12-01",
                "category": "餐饮",
                "amount_cents": 1250,
                "note": "午饭",
            }
        ]

    def test_不填分类默认为其他(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"

        code = main(["--db", str(db_path), "add", "12.5", "午饭", "-d", "2026-12-01"])

        assert code == 0
        assert capsys.readouterr().out == "已记录 #1：2026-12-01 其他 12.50 元 午饭\n"
        assert _read_all(db_path)[0]["category"] == "其他"

    def test_不填日期默认为今天(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        today = datetime.date.today().isoformat()

        code = main(["--db", str(db_path), "add", "12.5", "午饭"])

        assert code == 0
        assert capsys.readouterr().out == f"已记录 #1：{today} 其他 12.50 元 午饭\n"
        assert _read_all(db_path)[0]["date"] == today

    def test_连续记录时编号递增(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"

        main(["--db", str(db_path), "add", "12.5", "午饭", "-d", "2026-12-01"])
        capsys.readouterr()
        main(["--db", str(db_path), "add", "45", "教材", "-d", "2026-12-02"])

        assert capsys.readouterr().out == "已记录 #2：2026-12-02 其他 45.00 元 教材\n"

    @pytest.mark.parametrize("amount", ["abc", "0", "0.00", "-1", "12.345"])
    def test_金额不合法时报错(self, tmp_path, capsys, amount):
        db_path = tmp_path / "test.db"

        code = main(["--db", str(db_path), "add", amount, "午饭"])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert captured.err.startswith("错误：")
        assert _read_all(db_path) == []

    @pytest.mark.parametrize("note", ["", "   "])
    def test_说明为空时报错(self, tmp_path, capsys, note):
        db_path = tmp_path / "test.db"

        code = main(["--db", str(db_path), "add", "12.5", note])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.err.startswith("错误：")
        assert _read_all(db_path) == []

    @pytest.mark.parametrize("when", ["2026-02-30", "2026-13-01", "2026-1-5", "2026/12/01", "abc"])
    def test_日期不合法时报错(self, tmp_path, capsys, when):
        db_path = tmp_path / "test.db"

        code = main(["--db", str(db_path), "add", "12.5", "午饭", "-d", when])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.err.startswith("错误：")
        assert _read_all(db_path) == []


class TestList:
    """list 命令：按日期从新到旧显示记录。"""

    def test_没有记录时提示(self, tmp_path, capsys):
        code = main(["--db", str(tmp_path / "test.db"), "list"])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.out == "还没有记录。\n"
        assert captured.err == ""

    def test_输出表头和记录(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "45", "教材", "-c", "学习", "-d", "2026-12-02"])
        main(["--db", str(db_path), "add", "8", "洗衣液", "-c", "日常用品", "-d", "2026-12-03"])
        capsys.readouterr()

        code = main(["--db", str(db_path), "list"])

        assert code == 0
        assert capsys.readouterr().out == (
            "   #  日期        分类      金额(元)  说明\n"
            "   3  2026-12-03  日常用品      8.00  洗衣液\n"
            "   2  2026-12-02  学习         45.00  教材\n"
            "   1  2026-12-01  餐饮         12.50  午饭\n"
        )

    def test_同一天里后记的排在前面(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "12", "晚饭", "-d", "2026-12-01"])
        capsys.readouterr()

        main(["--db", str(db_path), "list"])

        lines = capsys.readouterr().out.splitlines()
        assert [line.split()[-1] for line in lines[1:]] == ["晚饭", "午饭"]

    def test_默认只显示最近十条(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        for number in range(1, 13):
            main(["--db", str(db_path), "add", "1", f"第{number}笔", "-d", "2026-12-01"])
        capsys.readouterr()

        main(["--db", str(db_path), "list"])

        lines = capsys.readouterr().out.splitlines()
        assert len(lines) == 11
        assert lines[1].endswith("第12笔")
        assert lines[-1].endswith("第3笔")

    def test_可以指定条数(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        for number in range(1, 5):
            main(["--db", str(db_path), "add", "1", f"第{number}笔", "-d", "2026-12-01"])
        capsys.readouterr()

        code = main(["--db", str(db_path), "list", "-n", "2"])

        assert code == 0
        lines = capsys.readouterr().out.splitlines()
        assert len(lines) == 3
        assert lines[1].endswith("第4笔")
        assert lines[2].endswith("第3笔")

    @pytest.mark.parametrize("limit", ["0", "-1", "abc", "1.5", "10abc", "", "²"])
    def test_条数不合法时报错(self, tmp_path, capsys, limit):
        code = main(["--db", str(tmp_path / "test.db"), "list", "-n", limit])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert captured.err.startswith("错误：")


class TestStats:
    """stats 命令：按月统计笔数、合计和分类明细。"""

    def test_输出总行和分类明细(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "45", "教材", "-c", "学习", "-d", "2026-12-02"])
        main(["--db", str(db_path), "add", "8", "洗衣液", "-c", "日常用品", "-d", "2026-12-03"])
        main(["--db", str(db_path), "add", "100", "聚餐", "-c", "餐饮", "-d", "2026-11-30"])
        capsys.readouterr()

        code = main(["--db", str(db_path), "stats", "-m", "2026-12"])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.err == ""
        assert captured.out == (
            "2026-12 共 3 笔，合计 65.50 元\n"
            "学习       45.00 元\n"
            "餐饮       12.50 元\n"
            "日常用品    8.00 元\n"
        )

    def test_同金额时按分类名排序(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "10", "打车", "-c", "交通", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "10", "午饭", "-c", "餐饮", "-d", "2026-12-02"])
        main(["--db", str(db_path), "add", "30", "教材", "-c", "学习", "-d", "2026-12-03"])
        capsys.readouterr()

        main(["--db", str(db_path), "stats", "-m", "2026-12"])

        lines = capsys.readouterr().out.splitlines()
        assert [line.split()[0] for line in lines[1:]] == ["学习", "交通", "餐饮"]

    def test_不填月份时统计本月(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        month = datetime.date.today().strftime("%Y-%m")
        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮"])
        capsys.readouterr()

        code = main(["--db", str(db_path), "stats"])

        assert code == 0
        assert capsys.readouterr().out.splitlines()[0] == f"{month} 共 1 笔，合计 12.50 元"

    def test_该月没有记录时只输出提示(self, tmp_path, capsys):
        code = main(["--db", str(tmp_path / "test.db"), "stats", "-m", "2026-12"])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.out == "2026-12 没有记录。\n"
        assert captured.err == ""

    def test_记录超过十条时也全部统计(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        for number in range(1, 13):
            main(["--db", str(db_path), "add", "1", f"第{number}笔", "-d", "2026-12-01"])
        capsys.readouterr()

        main(["--db", str(db_path), "stats", "-m", "2026-12"])

        lines = capsys.readouterr().out.splitlines()
        assert lines[0] == "2026-12 共 12 笔，合计 12.00 元"
        assert lines[1] == "其他   12.00 元"

    @pytest.mark.parametrize(
        "month", ["2026-13", "2026-1", "2026/12", "2026-12-01", "abc", ""]
    )
    def test_月份不合法时报错(self, tmp_path, capsys, month):
        code = main(["--db", str(tmp_path / "test.db"), "stats", "-m", month])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert captured.err.startswith("错误：")


class TestDatabasePath:
    """--db 和环境变量 LEDGER_DB 指定数据库位置。"""

    def test_使用环境变量指定的数据库(self, tmp_path, capsys, monkeypatch):
        db_path = tmp_path / "env.db"
        monkeypatch.setenv("LEDGER_DB", str(db_path))

        code = main(["add", "12.5", "午饭", "-d", "2026-12-01"])

        assert code == 0
        assert _read_all(db_path)[0]["note"] == "午饭"

    def test___db_优先于环境变量(self, tmp_path, capsys, monkeypatch):
        env_db = tmp_path / "env.db"
        arg_db = tmp_path / "arg.db"
        monkeypatch.setenv("LEDGER_DB", str(env_db))

        main(["--db", str(arg_db), "add", "12.5", "午饭", "-d", "2026-12-01"])

        assert _read_all(arg_db)[0]["note"] == "午饭"
        conn = connect(env_db)
        try:
            assert list_all(conn) == []
        finally:
            conn.close()


class TestExport:
    """export 命令：把记录导出成 CSV。"""

    def _read_rows(self, path):
        with open(path, encoding="utf-8-sig", newline="") as file:
            return list(csv.reader(file))

    def test_不填月份导出全部(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "100", "聚餐", "-c", "餐饮", "-d", "2026-11-30"])
        capsys.readouterr()
        out_path = tmp_path / "out.csv"

        code = main(["--db", str(db_path), "export", str(out_path)])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.err == ""
        assert captured.out == f"已导出 2 条记录到 {out_path}\n"
        assert len(self._read_rows(out_path)) == 3

    def test_填月份只导出该月(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01"])
        main(["--db", str(db_path), "add", "100", "聚餐", "-c", "餐饮", "-d", "2026-11-30"])
        capsys.readouterr()
        out_path = tmp_path / "out.csv"

        code = main(["--db", str(db_path), "export", str(out_path), "-m", "2026-12"])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.err == ""
        assert captured.out == f"已导出 1 条记录到 {out_path}\n"
        rows = self._read_rows(out_path)
        assert len(rows) == 2
        assert rows[1][0] == "2026-12-01"

    @pytest.mark.parametrize("month", ["2026-13", "2026-1", "2026/12", "abc"])
    def test_月份不合法时报错(self, tmp_path, capsys, month):
        db_path = tmp_path / "test.db"
        out_path = tmp_path / "out.csv"

        code = main(["--db", str(db_path), "export", str(out_path), "-m", month])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert captured.err.startswith("错误：")
        assert not out_path.exists()

    def test_写不进去时报错(self, tmp_path, capsys):
        db_path = tmp_path / "test.db"
        main(["--db", str(db_path), "add", "12.5", "午饭", "-d", "2026-12-01"])
        capsys.readouterr()
        dir_path = tmp_path / "一个目录"
        dir_path.mkdir()

        code = main(["--db", str(db_path), "export", str(dir_path)])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert captured.err.startswith("错误：")
