"""
数据库初始化与操作模块
使用 Python 标准库 sqlite3，无需额外安装
"""

import sqlite3
import hashlib
import os
import random
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "bank.db")


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 让查询结果支持字典式访问
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    """对密码进行 SHA256 哈希"""
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """初始化数据库表结构和默认管理员账号"""
    conn = get_connection()
    cursor = conn.cursor()

    # 管理员表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 账户表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            id_card TEXT NOT NULL,
            phone TEXT DEFAULT '',
            balance REAL DEFAULT 0.0,
            is_locked INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)
    # 兼容旧表
    migrations = [
        "ALTER TABLE accounts ADD COLUMN phone TEXT DEFAULT ''",
    ]
    for sql in migrations:
        try:
            cursor.execute(sql)
        except Exception:
            pass

    # 交易记录表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            balance_after REAL NOT NULL,
            related_account TEXT DEFAULT '',
            description TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    """)

    # 创建默认管理员（admin / admin123）
    existing = cursor.execute(
        "SELECT id FROM admins WHERE username = ?", ("admin",)
    ).fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            ("admin", hash_password("admin123"))
        )
        print("[数据库] 默认管理员已创建: admin / admin123")

    conn.commit()
    conn.close()
    print("[数据库] 初始化完成")


# ==================== 管理员相关操作 ====================

def verify_admin(username: str, password: str) -> dict | None:
    """验证管理员登录，成功返回管理员信息，失败返回 None"""
    conn = get_connection()
    row = conn.execute(
        "SELECT id, username FROM admins WHERE username = ? AND password_hash = ?",
        (username, hash_password(password))
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ==================== 账户相关操作 ====================

def luhn_checksum(card_digits: str) -> int:
    """Luhn 算法：根据前 N-1 位计算校验位"""
    digits = [int(d) for d in card_digits]
    for i in range(len(digits) - 1, -1, -2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    total = sum(digits)
    return (10 - (total % 10)) % 10


def generate_card_number(bank_prefix: str = "621700") -> str:
    """
    生成符合银联标准的 19 位银行卡号
    格式: 621700 + 12位随机 + 1位Luhn校验
    """
    # 生成中间12位随机数
    middle = ''.join([str(random.randint(0, 9)) for _ in range(12)])
    prefix_digits = bank_prefix + middle
    check_digit = luhn_checksum(prefix_digits)
    card_number = prefix_digits + str(check_digit)
    # 格式化: 每4位加空格
    return card_number


def format_card_number(card_number: str) -> str:
    """给银行卡号加空格：6217001234567890123 → 6217 0012 3456 7890 123"""
    if not card_number:
        return ''
    return ' '.join([card_number[i:i+4] for i in range(0, len(card_number), 4)])


def create_account(name: str, id_card: str, phone: str = "", initial_deposit: float = 0.0) -> dict:
    """开户，自动分配银行卡号作为账号"""
    conn = get_connection()
    account_number = generate_card_number()

    # 确保唯一
    while conn.execute("SELECT id FROM accounts WHERE account_number = ?", (account_number,)).fetchone():
        account_number = generate_card_number()

    cursor = conn.execute(
        "INSERT INTO accounts (account_number, name, id_card, phone, balance) VALUES (?, ?, ?, ?, ?)",
        (account_number, name, id_card, phone, initial_deposit)
    )
    account_id = cursor.lastrowid

    if initial_deposit > 0:
        conn.execute(
            "INSERT INTO transactions (account_id, type, amount, balance_after, description) VALUES (?, 'deposit', ?, ?, 'Initial deposit')",
            (account_id, initial_deposit, initial_deposit)
        )

    conn.commit()
    account = dict(conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone())
    conn.close()
    return account


def update_account(account_id: int, name: str = None, phone: str = None, id_card: str = None) -> dict | None:
    """更新账户信息（姓名、手机号、身份证号）"""
    conn = get_connection()
    acc = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    if not acc:
        conn.close()
        return None

    updates = []
    params = []
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if phone is not None:
        updates.append("phone = ?")
        params.append(phone)
    if id_card is not None:
        updates.append("id_card = ?")
        params.append(id_card)

    if updates:
        params.append(account_id)
        conn.execute(f"UPDATE accounts SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()

    row = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_account_by_name(name: str) -> list[dict]:
    """按姓名精确或模糊匹配账户"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM accounts WHERE name LIKE ? OR name = ?",
        (f"%{name}%", name)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_account(account_id: int = None, account_number: str = None) -> dict | None:
    """查询单个账户（按ID或账号）"""
    conn = get_connection()
    if account_id:
        row = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    elif account_number:
        row = conn.execute("SELECT * FROM accounts WHERE account_number = ?", (account_number,)).fetchone()
    else:
        conn.close()
        return None
    conn.close()
    return dict(row) if row else None


def get_all_accounts(search: str = "") -> list[dict]:
    """获取所有账户列表，支持按姓名/账号搜索"""
    conn = get_connection()
    if search:
        rows = conn.execute(
            "SELECT * FROM accounts WHERE name LIKE ? OR account_number LIKE ? ORDER BY created_at DESC",
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM accounts ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_balance(account_id: int, amount: float) -> dict | None:
    """更新余额（正数为存入，负数为取出），返回更新后的账户"""
    conn = get_connection()
    account = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    if not account:
        conn.close()
        return None

    new_balance = account["balance"] + amount
    conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_balance, account_id))
    conn.commit()

    updated = dict(conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone())
    conn.close()
    return updated


def close_account(account_id: int) -> bool:
    """销户（删除账户及其交易记录）"""
    conn = get_connection()
    conn.execute("DELETE FROM transactions WHERE account_id = ?", (account_id,))
    conn.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
    conn.commit()
    conn.close()
    return True


def set_account_lock(account_id: int, locked: bool) -> dict | None:
    """锁定/解锁账户"""
    conn = get_connection()
    conn.execute("UPDATE accounts SET is_locked = ? WHERE id = ?", (1 if locked else 0, account_id))
    conn.commit()
    row = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ==================== 交易相关操作 ====================

def deposit(account_id: int, amount: float, description: str = "柜台存款") -> dict | None:
    """存款"""
    account = update_balance(account_id, amount)
    if not account:
        return None
    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (account_id, type, amount, balance_after, description) VALUES (?, 'deposit', ?, ?, ?)",
        (account_id, amount, account["balance"], description)
    )
    conn.commit()
    conn.close()
    return account


def withdraw(account_id: int, amount: float, description: str = "柜台取款") -> dict | None:
    """取款"""
    account = get_account(account_id=account_id)
    if not account or account["balance"] < amount:
        return None
    account = update_balance(account_id, -amount)
    if not account:
        return None
    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (account_id, type, amount, balance_after, description) VALUES (?, 'withdraw', ?, ?, ?)",
        (account_id, amount, account["balance"], description)
    )
    conn.commit()
    conn.close()
    return account


def transfer(from_id: int, to_account_number: str, amount: float, description: str = "转账") -> dict | None:
    """转账：从 from_id 转给 to_account_number"""
    from_acc = get_account(account_id=from_id)
    to_acc = get_account(account_number=to_account_number)

    if not from_acc or not to_acc:
        return None
    if from_acc["balance"] < amount:
        return None
    if from_acc["id"] == to_acc["id"]:
        return None

    # 扣款
    update_balance(from_id, -amount)
    # 入账
    update_balance(to_acc["id"], amount)

    # 重新获取最新余额
    from_acc = get_account(account_id=from_id)
    to_acc = get_account(account_id=to_acc["id"])

    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (account_id, type, amount, balance_after, related_account, description) VALUES (?, 'transfer_out', ?, ?, ?, ?)",
        (from_id, amount, from_acc["balance"], to_account_number, description)
    )
    conn.execute(
        "INSERT INTO transactions (account_id, type, amount, balance_after, related_account, description) VALUES (?, 'transfer_in', ?, ?, ?, ?)",
        (to_acc["id"], amount, to_acc["balance"], from_acc["account_number"], description)
    )
    conn.commit()
    conn.close()
    return from_acc


def get_transactions(account_id: int) -> list[dict]:
    """获取账户的交易记录"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY created_at DESC",
        (account_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_transactions(limit: int = 100) -> list[dict]:
    """获取所有交易记录"""
    conn = get_connection()
    rows = conn.execute(
        """SELECT t.*, a.name, a.account_number
           FROM transactions t
           LEFT JOIN accounts a ON t.account_id = a.id
           ORDER BY t.created_at DESC
           LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_statistics() -> dict:
    """获取系统统计数据"""
    conn = get_connection()
    total_accounts = conn.execute("SELECT COUNT(*) as c FROM accounts").fetchone()["c"]
    total_balance = conn.execute("SELECT COALESCE(SUM(balance), 0) as s FROM accounts").fetchone()["s"]
    total_transactions = conn.execute("SELECT COUNT(*) as c FROM transactions").fetchone()["c"]
    today = datetime.now().strftime("%Y-%m-%d")
    today_transactions = conn.execute(
        "SELECT COUNT(*) as c FROM transactions WHERE created_at LIKE ?", (f"{today}%",)
    ).fetchone()["c"]
    conn.close()
    return {
        "total_accounts": total_accounts,
        "total_balance": round(total_balance, 2),
        "total_transactions": total_transactions,
        "today_transactions": today_transactions,
    }
