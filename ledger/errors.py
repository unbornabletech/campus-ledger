"""程序自己定义的异常。"""


class LedgerError(Exception):
    """用户输入有误时抛出，由 cli.main() 统一打印。"""
