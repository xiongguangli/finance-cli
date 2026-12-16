# 记账工具

基于 Python + Streamlit + SQLite 的网页记账工具。

## 功能

- 添加账目（金额、分类、日期、备注）
- 查看账目列表，按月份、分类筛选
- 删除账目（下拉选择 + 删除按钮）
- 分类统计：柱状图 + 统计表（笔数、合计、占比）

预设分类：餐饮、交通、购物、娱乐、居住、其他。

## 运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 <http://localhost:8501>。

## 文件说明

| 文件 | 作用 |
|---|---|
| `app.py` | 页面层，Streamlit 界面 |
| `db.py` | 数据层，SQLite 增删查与统计 |
| `finance.db` | 数据库文件，首次运行自动创建（已加入 `.gitignore`） |
