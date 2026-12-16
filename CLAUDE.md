# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

个人支出记账 Web 工具，技术栈 Python + Streamlit + SQLite。仅做支出（无收入），预设 6 个分类：餐饮、交通、购物、娱乐、居住、其他。用户是编程新手，代码需保持简单、注释清晰、中文界面。

## 常用命令

```bash
streamlit run app.py          # 启动应用，http://localhost:8501
pip install -r requirements.txt
```

无自动化测试套件。可用 Streamlit 自带的 `AppTest` 做无头验证，验证时把 `db.DB_PATH` 指到临时目录避免污染真实数据：

```python
import tempfile, os
from streamlit.testing.v1 import AppTest
import db
db.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")
at = AppTest.from_file("app.py", default_timeout=30).run()
assert not at.exception
```

## 架构

两层结构，只有两个模块：

- `db.py` — 数据层。所有 SQL 都在这里，`app.py` 不直接写 SQL。模块级常量 `DB_PATH`（`finance.db`，与脚本同目录）、`CATEGORIES`。数据库连接用 `sqlite3.Row` 使查询结果可按列名访问。日期以 `TEXT` 存 `YYYY-MM-DD`，按月筛选靠 `substr(date, 1, 7) = 'YYYY-MM'`。
- `app.py` — 页面层。顶层调用 `db.init_db()`（Streamlit 每次交互都会重跑整个脚本），用 `st.tabs` 分四个功能页：添加账目、查看列表、删除账目、分类统计。

### Streamlit 约定

- 写操作（添加/删除）后 `st.rerun()` 刷新全页。成功提示通过 `st.session_state["flash"]` 传递，在 `st.rerun()` 之后于标题下方显示一次并 `pop` 掉（`st.rerun` 会重置到第一个标签页，所以提示不能放在某个标签页内）。
- 下拉框「不筛选」统一用 `ALL = "全部"` 哨兵值，传给 `db` 函数前转成 `None`。
- 需跨重跑保持状态的控件（两个页面的月份筛选、列表的分类筛选）都给了显式 `key`。
- 统计柱状图用 `st.bar_chart`（Streamlit 内置 Altair），不引入额外图表依赖。

## 注意事项

- `finance.db` 已加入 `.gitignore`，不要提交。
- `records` 表有 `CHECK (amount > 0)`，`add_record` 也会校验分类和金额。
- 依赖仅 `streamlit`（pandas 随 streamlit 安装），不要为小功能引入新依赖。
