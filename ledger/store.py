"""所有数据库读写。"""

import sqlite3

_SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    date         TEXT    NOT NULL,
    category     TEXT    NOT NULL,
    amount_cents INTEGER NOT NULL,
    note         TEXT    NOT NULL
)
"""


def connect(db_path: str) -> sqlite3.Connection:
    """打开数据库并准备好表结构。调用方负责关闭连接。"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(_SCHEMA)
    conn.commit()
    return conn


def add_record(
    conn: sqlite3.Connection, date: str, category: str, amount_cents: int, note: str
) -> int:
    """插入一条记录，返回它的编号。"""
    cursor = conn.execute(
        "INSERT INTO records (date, category, amount_cents, note) VALUES (?, ?, ?, ?)",
        (date, category, amount_cents, note),
    )
    conn.commit()
    return cursor.lastrowid


def list_all(conn: sqlite3.Connection, limit: int | None = None) -> list[dict]:
    """按日期从新到旧返回记录；同一天里后记的排在前面。"""
    sql = "SELECT id, date, category, amount_cents, note FROM records ORDER BY date DESC, id DESC"
    params: tuple = ()
    if limit is not None:
        sql += " LIMIT ?"
        params = (limit,)
    return [dict(row) for row in conn.execute(sql, params)]
