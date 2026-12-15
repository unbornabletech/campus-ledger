"""命令行参数解析、输入校验和打印。"""

import argparse
import os
import sys
import unicodedata
from datetime import date, datetime

from .errors import LedgerError
from .exporter import export_csv
from .money import format_amount, parse_amount
from .stats import sum_by_category, sum_by_month
from .store import add_record, connect, list_all

DEFAULT_DB = "ledger.db"
DEFAULT_CATEGORY = "其他"
DEFAULT_LIST_LIMIT = 10


def _parse_date(text: str) -> str:
    """校验 YYYY-MM-DD 格式的日期，返回原文；非法输入抛 LedgerError。"""
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise LedgerError(f"日期格式不对：{text!r}，应为 YYYY-MM-DD") from None
    # 要求格式化回去和原文完全一致，拒绝 2026-1-5 这类写法。
    if parsed.strftime("%Y-%m-%d") != text:
        raise LedgerError(f"日期格式不对：{text!r}，应为 YYYY-MM-DD")
    return text


def _parse_month(text: str | None) -> str:
    """校验 YYYY-MM 格式的月份，None 表示本月；非法输入抛 LedgerError。"""
    if text is None:
        return date.today().strftime("%Y-%m")
    try:
        parsed = datetime.strptime(text, "%Y-%m")
    except ValueError:
        raise LedgerError(f"月份格式不对：{text!r}，应为 YYYY-MM") from None
    # 要求格式化回去和原文完全一致，拒绝 2026-1 这类写法。
    if parsed.strftime("%Y-%m") != text:
        raise LedgerError(f"月份格式不对：{text!r}，应为 YYYY-MM")
    return text


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger", description="校园记账本")
    parser.add_argument("--db", help="数据库文件路径，默认 ledger.db")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="记一笔")
    add_parser.add_argument("amount", help="金额（元，最多两位小数）")
    add_parser.add_argument("note", help="说明")
    add_parser.add_argument("-c", "--category", default=DEFAULT_CATEGORY, help="分类，默认“其他”")
    add_parser.add_argument("-d", "--date", help="日期 YYYY-MM-DD，默认今天")

    list_parser = subparsers.add_parser("list", help="看最近的记录")
    list_parser.add_argument("-n", "--limit", help=f"显示条数，默认 {DEFAULT_LIST_LIMIT}")

    stats_parser = subparsers.add_parser("stats", help="按月统计")
    stats_parser.add_argument("-m", "--month", help="月份 YYYY-MM，默认本月")

    export_parser = subparsers.add_parser("export", help="导出 CSV")
    export_parser.add_argument("path", help="导出文件路径")
    export_parser.add_argument("-m", "--month", help="月份 YYYY-MM，不填导出全部")

    return parser


def _db_path(args: argparse.Namespace) -> str:
    """--db 优先，其次环境变量 LEDGER_DB，最后用默认值。"""
    return args.db or os.environ.get("LEDGER_DB") or DEFAULT_DB


def _parse_limit(text: str) -> int:
    """校验条数是正整数，非法输入抛 LedgerError。"""
    try:
        limit = int(text)
    except ValueError:
        raise LedgerError(f"条数必须是正整数：{text!r}") from None
    if limit <= 0:
        raise LedgerError(f"条数必须是正整数：{text!r}")
    return limit


def _display_width(text: str) -> int:
    """按终端显示宽度计算文本长度：中文等全角字符占两列。"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def _pad(text: str, width: int, right: bool = False) -> str:
    """按显示宽度补空格到 width 列，默认左对齐。"""
    spaces = " " * max(width - _display_width(text), 0)
    return spaces + text if right else text + spaces


def _format_row(number: str, when: str, category: str, amount: str, note: str) -> str:
    """拼一行：编号和金额右对齐，日期和分类左对齐。"""
    return (
        f"{_pad(number, 4, right=True)}  {_pad(when, 10)}  "
        f"{_pad(category, 10)}{_pad(amount, 8, right=True)}  {note}"
    )


_HEADER = _format_row("#", "日期", "分类", "金额(元)", "说明")


def cmd_add(args: argparse.Namespace) -> None:
    """add 命令：校验输入、写入数据库并打印结果。"""
    amount_cents = parse_amount(args.amount)
    if not args.note.strip():
        raise LedgerError("说明不能为空")
    when = _parse_date(args.date) if args.date is not None else date.today().isoformat()

    conn = connect(_db_path(args))
    try:
        record_id = add_record(conn, when, args.category, amount_cents, args.note)
    finally:
        conn.close()

    print(
        f"已记录 #{record_id}：{when} {args.category} "
        f"{format_amount(amount_cents)} 元 {args.note}"
    )


def cmd_list(args: argparse.Namespace) -> None:
    """list 命令：查询最近若干条记录并按列打印。"""
    limit = _parse_limit(args.limit) if args.limit is not None else DEFAULT_LIST_LIMIT

    conn = connect(_db_path(args))
    try:
        records = list_all(conn, limit=limit)
    finally:
        conn.close()

    if not records:
        print("还没有记录。")
        return

    print(_HEADER)
    for record in records:
        print(
            _format_row(
                str(record["id"]),
                record["date"],
                record["category"],
                format_amount(record["amount_cents"]),
                record["note"],
            )
        )


def cmd_stats(args: argparse.Namespace) -> None:
    """stats 命令：按月汇总笔数、合计和分类明细。"""
    month = _parse_month(args.month)

    conn = connect(_db_path(args))
    try:
        records = list_all(conn)
    finally:
        conn.close()

    count, total = sum_by_month(records, month)
    if count == 0:
        print(f"{month} 没有记录。")
        return

    print(f"{month} 共 {count} 笔，合计 {format_amount(total)} 元")
    by_category = sum_by_category(records, month)
    # 分类名按显示宽度左对齐，金额右对齐，和 list 的表格风格一致。
    width = max(_display_width(category) for category in by_category)
    for category, cents in by_category.items():
        print(f"{_pad(category, width)}{_pad(format_amount(cents), 8, right=True)} 元")


def cmd_export(args: argparse.Namespace) -> None:
    """export 命令：把记录（可按月筛选）导出成 CSV 文件。"""
    month = _parse_month(args.month) if args.month is not None else None

    conn = connect(_db_path(args))
    try:
        records = list_all(conn)
    finally:
        conn.close()

    if month is not None:
        records = [record for record in records if record["date"][:7] == month]

    count = export_csv(records, args.path)
    print(f"已导出 {count} 条记录到 {args.path}")


_COMMANDS = {"add": cmd_add, "list": cmd_list, "stats": cmd_stats, "export": cmd_export}


def main(argv: list[str] | None = None) -> int:
    """程序入口：解析参数、分发命令，用户输入有误时打印“错误：”并返回 2。"""
    args = _build_parser().parse_args(argv)
    try:
        _COMMANDS[args.command](args)
    except LedgerError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0
