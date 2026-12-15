# 开发计划

每个小任务做完后把 `[ ]` 改成 `[x]`。下面命令里的 `python` 指虚拟环境里的 Python。

## M1 记账和查看（分支 feat/add-list）

- [x] 1.1 `ledger/money.py` 金额解析与格式化，`ledger/store.py` 建表、插入、查询。验证：`tests/test_money.py`、`tests/test_store.py` 通过
- [x] 1.2 `add` 命令。验证：`python -m ledger add 12.5 午饭 -c 餐饮` 输出"已记录 #1…"，`tests/test_cli.py` 通过
- [x] 1.3 `list` 命令，默认显示最近 10 条。验证：先 add 三条再 list，顺序从新到旧

## M2 统计（分支 feat/stats）

- [x] 2.1 `ledger/stats.py` 的 `sum_by_month()`。验证：`tests/test_stats.py` 通过
- [x] 2.2 `sum_by_category()`，空月份返回空字典。验证：`tests/test_stats.py` 通过
- [x] 2.3 `stats` 命令和输出格式。验证：`python -m ledger stats -m 2026-12`

## M3 导出和文档（分支 feat/export）

- [x] 3.1 `ledger/exporter.py` 和 `export` 命令。验证：导出的 CSV 用 Excel 打开，中文不乱码
- [x] 3.2 `README.md` 使用说明。验证：全新克隆后只照 README 操作能跑通
