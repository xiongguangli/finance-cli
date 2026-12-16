"""记账工具页面层：基于 Streamlit。

运行方式：streamlit run app.py
四个标签页：添加账目 / 查看列表 / 删除账目 / 分类统计。
"""

from datetime import date

import pandas as pd
import streamlit as st

import db

# Streamlit 每次交互都会把整个脚本重新跑一遍，所以每次启动先确保表存在
db.init_db()

st.set_page_config(page_title="记账工具", page_icon="💰", layout="wide")
st.title("💰 记账工具")

# 操作成功提示：写进 session_state，st.rerun() 之后再显示一次
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

tab_add, tab_list, tab_delete, tab_stats = st.tabs(
    ["添加账目", "查看列表", "删除账目", "分类统计"]
)

ALL = "全部"  # 下拉框里表示「不筛选」的选项


# ---------------------------------------------------------------- 添加账目
with tab_add:
    st.subheader("添加一笔支出")
    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input(
                "金额（元）", min_value=0.01, step=0.01, format="%.2f"
            )
            category = st.selectbox("分类", db.CATEGORIES)
        with col2:
            record_date = st.date_input("日期", value=date.today())
            note = st.text_input("备注（可选）", max_chars=100)
        submitted = st.form_submit_button("保存账目")

    if submitted:
        db.add_record(amount, category, record_date.isoformat(), note)
        st.session_state["flash"] = f"已添加：{category} ¥{amount:.2f}（{record_date}）"
        st.rerun()


# ---------------------------------------------------------------- 查看列表
with tab_list:
    st.subheader("账目列表")
    months = db.list_months()

    col1, col2 = st.columns(2)
    with col1:
        month_filter = st.selectbox(
            "月份", [ALL] + months, key="list_month"
        )
    with col2:
        category_filter = st.selectbox(
            "分类", [ALL] + db.CATEGORIES, key="list_category"
        )

    records = db.list_records(
        month=None if month_filter == ALL else month_filter,
        category=None if category_filter == ALL else category_filter,
    )

    if not records:
        st.info("没有符合条件的账目。")
    else:
        df = pd.DataFrame(records)
        df = df[["id", "date", "category", "amount", "note"]]
        df["amount"] = df["amount"].map(lambda v: f"¥{v:.2f}")
        df = df.rename(
            columns={
                "id": "ID",
                "date": "日期",
                "category": "分类",
                "amount": "金额",
                "note": "备注",
            }
        )
        st.dataframe(df, hide_index=True)

        total = sum(r["amount"] for r in records)
        st.caption(f"共 {len(records)} 条，合计 ¥{total:.2f}")


# ---------------------------------------------------------------- 删除账目
with tab_delete:
    st.subheader("删除账目")
    all_records = db.list_records()

    if not all_records:
        st.info("暂无可删除的账目。")
    else:
        # 把每条账目格式化成一行文字，方便在下拉框里辨认
        def format_record(record_id):
            r = next(x for x in all_records if x["id"] == record_id)
            note_part = f" | {r['note']}" if r["note"] else ""
            return (
                f"#{r['id']} | {r['date']} | {r['category']} | "
                f"¥{r['amount']:.2f}{note_part}"
            )

        selected_id = st.selectbox(
            "选择要删除的账目",
            options=[r["id"] for r in all_records],
            format_func=format_record,
        )
        if st.button("删除这条账目", type="primary"):
            db.delete_record(selected_id)
            st.session_state["flash"] = f"已删除账目 #{selected_id}"
            st.rerun()


# ---------------------------------------------------------------- 分类统计
with tab_stats:
    st.subheader("分类统计")
    months = db.list_months()
    month_filter = st.selectbox("月份", [ALL] + months, key="stats_month")

    summary = db.summary_by_category(
        month=None if month_filter == ALL else month_filter
    )

    if not summary:
        st.info("暂无数据可统计。")
    else:
        grand_total = sum(row["total"] for row in summary)

        # 柱状图：x 轴分类，y 轴金额
        chart_df = pd.DataFrame(
            [{"分类": row["category"], "金额": row["total"]} for row in summary]
        )
        st.bar_chart(chart_df, x="分类", y="金额")

        # 统计表：笔数 / 合计 / 占比
        table_df = pd.DataFrame(
            [
                {
                    "分类": row["category"],
                    "笔数": row["count"],
                    "合计金额": f"¥{row['total']:.2f}",
                    "占比": f"{row['total'] / grand_total * 100:.1f}%",
                }
                for row in summary
            ]
        )
        st.dataframe(table_df, hide_index=True)
        st.caption(f"总计：{len(summary)} 个分类，合计 ¥{grand_total:.2f}")
