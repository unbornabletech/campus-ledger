# campus-ledger（校园记账本）

命令行记账工具。只用 Python 标准库和 SQLite，测试用 pytest。

## 常用命令

- 安装依赖：`./.venv/Scripts/python -m pip install -r requirements-dev.txt`
- 跑全部测试：`./.venv/Scripts/python -m pytest -q`
- 运行：`./.venv/Scripts/python -m ledger --help`
- 上面的写法在 PowerShell 和 Git Bash 里都能用；macOS / Linux 把 `Scripts` 换成 `bin`

## 目录

- `ledger/cli.py`：命令行参数解析，只负责解析、校验输入和打印
- `ledger/store.py`：所有数据库读写
- `ledger/money.py`：金额在"元"的文本和"分"的整数之间转换
- `ledger/stats.py`：统计计算，纯函数，不碰数据库
- `ledger/exporter.py`：导出 CSV
- `ledger/errors.py`：`LedgerError`，所有"用户输入有误"都抛它
- `tests/`：测试文件与被测模块同名，如 `tests/test_store.py`
- `docs/spec.md` 需求，`docs/plan.md` 计划，`docs/HANDOFF.md` 当前进度

## 约定

- 金额以"分"为单位存成整数，显示时再换算成元
- 不引入第三方运行时依赖；确实需要时先问我
- 新功能先写测试，再写实现
- 测试里的数据库一律用 pytest 的 `tmp_path`，不要读写项目目录下的 `ledger.db`
- 代码注释和提交信息用中文

## 工作流程

1. 开工先读 `docs/HANDOFF.md`
2. 一次只做 `docs/plan.md` 里的一个小任务，做完把它勾掉
3. 改完跑全部测试，全部通过才算完成
4. 收工或我说"交接"时，更新 `docs/HANDOFF.md`

## 不要做

- 不要执行 `git push --force`、`git reset --hard`、删除分支；需要时先问我
- 不要改 `docs/spec.md` 里的需求；觉得需求有问题就告诉我
- 不要把密钥、`.env`、`*.db` 提交进仓库
