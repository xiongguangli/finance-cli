"""数据层：所有对 SQLite 数据库的读写都集中在这里。

app.py 只调用这里的函数，不直接写 SQL。
"""

import os
import sqlite3

# 数据库文件放在脚本同目录下，避免受启动时工作目录影响
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance.db")

# 预设的 6 个支出分类
CATEGORIES = ["餐饮", "交通", "购物", "娱乐", "居住", "其他"]


def _connect():
    """打开数据库连接，并让查询结果可以按列名访问（如 row["amount"]）。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库：表不存在就创建（已存在则什么都不做）。"""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                amount   REAL NOT NULL CHECK (amount > 0),
                category TEXT NOT NULL,
                date     TEXT NOT NULL,           -- 格式 YYYY-MM-DD
                note     TEXT NOT NULL DEFAULT ''
            )
            """
        )


def add_record(amount, category, date, note=""):
    """新增一条账目。date 为 'YYYY-MM-DD' 字符串。返回新记录的 id。"""
    if category not in CATEGORIES:
        raise ValueError(f"未知分类: {category}")
    if amount <= 0:
        raise ValueError("金额必须大于 0")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO records (amount, category, date, note) VALUES (?, ?, ?, ?)",
            (float(amount), category, str(date), note.strip()),
        )
        return cur.lastrowid


def list_records(month=None, category=None):
    """查询账目列表，可按月份（'YYYY-MM'）和分类筛选，条件为 None 表示不筛选。

    返回 list[dict]，按日期倒序、同日期按 id 倒序。
    """
    sql = "SELECT id, amount, category, date, note FROM records WHERE 1=1"
    params = []
    if month:
        # date 字段前 7 位就是 'YYYY-MM'
        sql += " AND substr(date, 1, 7) = ?"
        params.append(month)
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY date DESC, id DESC"
    with _connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def delete_record(record_id):
    """按 id 删除一条账目，返回是否真的删掉了。"""
    with _connect() as conn:
        cur = conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
        return cur.rowcount > 0


def list_months():
    """返回账目中出现过的所有月份（'YYYY-MM'），从新到旧。"""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT DISTINCT substr(date, 1, 7) AS month FROM records ORDER BY month DESC"
        ).fetchall()
    return [row["month"] for row in rows]


def summary_by_category(month=None):
    """按分类汇总（笔数、合计金额），可限定某个月份。

    返回 list[dict]，每项含 category / count / total，按 total 从大到小排序。
    """
    sql = (
        "SELECT category, COUNT(*) AS count, SUM(amount) AS total "
        "FROM records WHERE 1=1"
    )
    params = []
    if month:
        sql += " AND substr(date, 1, 7) = ?"
        params.append(month)
    sql += " GROUP BY category ORDER BY total DESC"
    with _connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]
