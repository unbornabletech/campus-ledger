# campus-ledger（校园记账本）

一个命令行记账工具：记一笔开销、看最近的记录、按月按分类统计、导出 CSV。
只用 Python 标准库和 SQLite，没有第三方运行时依赖。

## 安装

需要 Python 3.10 或更高版本。在仓库根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

macOS / Linux 把第二行换成 `source .venv/bin/activate`。

`requirements-dev.txt` 里只有 pytest，是跑测试用的。只想使用程序的话，前两行就够了，不需要装任何东西。

## 使用

四个命令的格式：

| 命令 | 作用 | 参数 |
| --- | --- | --- |
| `add <金额> <说明>` | 记一笔 | `-c 分类`（默认“其他”），`-d 日期`（`YYYY-MM-DD`，默认今天） |
| `list` | 看最近的记录，新的在前 | `-n 条数`（默认 10） |
| `stats` | 某个月的总额和各分类金额 | `-m 月份`（`YYYY-MM`，默认本月） |
| `export <文件路径>` | 导出 CSV | `-m 月份`（不填则导出全部） |

所有命令的运行方式是 `python -m ledger <命令> [参数]`。

### add 记一笔

```powershell
python -m ledger add 12.5 午饭 -c 餐饮 -d 2026-12-01
```

输出：

```text
已记录 #1：2026-12-01 餐饮 12.50 元 午饭
```

分类不填默认为“其他”，日期不填默认为今天。金额必须大于 0、最多两位小数。

下面按顺序再记几笔，作为后面几个命令的示例数据：

```powershell
python -m ledger add 12 晚饭 -c 餐饮 -d 2026-12-02
python -m ledger add 45 教材 -c 学习 -d 2026-12-03
python -m ledger add 6 洗衣液 -c 日常用品 -d 2026-12-03
python -m ledger add 8 奶茶 -c 餐饮 -d 2026-11-30
```

每笔的输出依次是：

```text
已记录 #2：2026-12-02 餐饮 12.00 元 晚饭
已记录 #3：2026-12-03 学习 45.00 元 教材
已记录 #4：2026-12-03 日常用品 6.00 元 洗衣液
已记录 #5：2026-11-30 餐饮 8.00 元 奶茶
```

### list 看列表

```powershell
python -m ledger list
```

输出（按日期从新到旧，同一天里后记的在前）：

```text
   #  日期        分类      金额(元)  说明
   4  2026-12-03  日常用品      6.00  洗衣液
   3  2026-12-03  学习         45.00  教材
   2  2026-12-02  餐饮         12.00  晚饭
   1  2026-12-01  餐饮         12.50  午饭
   5  2026-11-30  餐饮          8.00  奶茶
```

`-n` 可控制显示条数，例如 `python -m ledger list -n 3`。没有记录时输出 `还没有记录。`。

### stats 按月统计

```powershell
python -m ledger stats -m 2026-12
```

输出（第一行是当月笔数和合计，之后每个分类一行，金额从大到小）：

```text
2026-12 共 4 笔，合计 75.50 元
学习       45.00 元
餐饮       24.50 元
日常用品    6.00 元
```

`-m` 不填默认为本月。该月没有记录时只输出 `<月份> 没有记录。`。

### export 导出 CSV

```powershell
python -m ledger export 十二月.csv -m 2026-12
```

输出：

```text
已导出 4 条记录到 十二月.csv
```

不填 `-m` 时导出全部记录：

```powershell
python -m ledger export 全部.csv
```

```text
已导出 5 条记录到 全部.csv
```

导出的 CSV 按日期从旧到新排列，列为 日期、分类、金额(元)、说明，例如 `十二月.csv` 的内容是：

```text
日期,分类,金额(元),说明
2026-12-01,餐饮,12.50,午饭
2026-12-02,餐饮,12.00,晚饭
2026-12-03,学习,45.00,教材
2026-12-03,日常用品,6.00,洗衣液
```

文件编码是带 BOM 的 UTF-8，用 Excel 直接打开中文不会乱码；目标文件已存在时直接覆盖。

## 说明

- 金额以“分”为单位存成整数，显示时再换算成元，避免浮点误差。
- 数据存在当前目录下的 `ledger.db` 里。想换位置，用 `python -m ledger --db 路径 <命令>`，或者设置环境变量 `LEDGER_DB`（两者都有时 `--db` 优先）。
- 输入有误时，程序在标准错误输出一行以“错误：”开头的说明，退出码为 2；成功时退出码为 0。

## 运行测试

```powershell
python -m pytest -q
```

目前全部通过（`110 passed`）。

## 目录

```text
ledger/
  cli.py        命令行参数解析、输入校验、打印
  store.py      数据库读写
  money.py      金额在“元”和“分”之间转换
  stats.py      统计计算（纯函数）
  exporter.py   导出 CSV
  errors.py     LedgerError
tests/          与模块同名的测试
docs/
  spec.md       需求规格
  plan.md       开发计划
  HANDOFF.md    交接记录
AGENTS.md       给 coding agent 看的项目规矩
CLAUDE.md       只有一行，把 Claude Code 指向 AGENTS.md
```

## 关于这个仓库

这是《Coding Agent 交接与模型切换》实验的参考实现，提交历史、测试数量和交接记录都可以用 `git log`、`git tag` 逐条核对。
