import pandas as pd
import streamlit as st

from Preprocessing.data_cleaning import DataPreprocessor
from analysis.business_analysis import BusinessAnalyzer
from visualization.charts import ChartBuilder
from llm.insight_generator import InsightGenerator
from report.pdf_report import generate_pdf_report   # ✅ CORRECT IMPORT

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Smart Analytics Chatbot",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🧠 Smart Analytics Chatbot")
st.caption("AI-powered adaptive business analytics")

# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.title("📊 Navigation")
st.sidebar.markdown("Upload data and explore insights")

show_preprocess = st.sidebar.checkbox("🧹 Show preprocessing report", True)
enable_ai = st.sidebar.checkbox("🧠 Enable AI insights", True)

st.sidebar.markdown("---")
st.sidebar.info("Supports time-based & non-time analytics")

# ==================================================
# HELPER FUNCTION
# ==================================================
def detect_column(df, keywords, numeric_only=False):
    for col in df.columns:
        name = col.lower()
        for kw in keywords:
            if kw in name:
                if numeric_only:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        return col
                else:
                    return col
    return None

# ==================================================
# FILE UPLOAD
# ==================================================
uploaded_file = st.file_uploader("📂 Upload Business CSV", type=["csv"])

if not uploaded_file:
    st.info("👆 Upload a CSV file to begin analysis")
    st.stop()

df = pd.read_csv(uploaded_file)

# ==================================================
# PREPROCESSING
# ==================================================
processor = DataPreprocessor(df)
clean_df, report = processor.preprocess()

if show_preprocess:
    st.subheader("🧹 Data Preprocessing Report")
    st.json(report)

# ==================================================
# COLUMN DETECTION
# ==================================================
date_col = detect_column(clean_df, ["date", "time", "month", "year"])
sales_col = detect_column(clean_df, ["sales", "revenue", "amount"], numeric_only=True)
profit_col = detect_column(clean_df, ["profit", "margin", "income"], numeric_only=True)
category_col = detect_column(clean_df, ["region", "category", "product", "segment"])

st.subheader("🔍 Auto-Detected Columns")
st.write({
    "Date": date_col,
    "Sales": sales_col,
    "Profit": profit_col,
    "Category": category_col
})

analyzer = BusinessAnalyzer(clean_df)
charts = ChartBuilder()

# ==================================================
# KPI CARDS
# ==================================================
st.markdown("## 📌 Key Business KPIs")

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric("💰 Total Sales",
              f"{clean_df[sales_col].sum():,.0f}" if sales_col else "N/A")

with k2:
    st.metric("📈 Total Profit",
              f"{clean_df[profit_col].sum():,.0f}" if profit_col else "N/A")

with k3:
    st.metric("📦 Records", clean_df.shape[0])

with k4:
    st.metric("🏆 Top Category",
              clean_df[category_col].mode()[0] if category_col else "N/A")

st.markdown("---")

# ==================================================
# TABS
# ==================================================
tab_time, tab_desc, tab_summary = st.tabs(
    ["⏱️ Time Analysis", "📊 Descriptive Analysis", "📋 Summary"]
)

# ==================================================
# TAB 1 — TIME ANALYSIS
# ==================================================
with tab_time:
    st.markdown("### ⏱️ Time-Based Performance")

    if date_col and sales_col:
        trend_df, trend_insight = analyzer.sales_trend(date_col, sales_col)

        if trend_df is not None:
            st.plotly_chart(
                charts.line_chart(trend_df, date_col, sales_col, "📈 Sales Trend"),
                use_container_width=True
            )
            st.success(trend_insight)
    else:
        st.info("Time-based analysis not available (no date column).")

# ==================================================
# TAB 2 — DESCRIPTIVE ANALYSIS
# ==================================================
with tab_desc:
    st.markdown("### 📊 Category & Segment Analysis")

    if sales_col and category_col:
        cat_df, cat_insight = analyzer.category_performance(
            category_col, sales_col, profit_col
        )

        if cat_df is not None:
            st.plotly_chart(
                charts.bar_chart(cat_df, category_col, sales_col,
                                 "📊 Category Performance"),
                use_container_width=True
            )
            st.info(cat_insight)

    if category_col and profit_col:
        loss_df, loss_insight = analyzer.loss_segments(category_col, profit_col)

        if loss_df is not None:
            st.plotly_chart(
                charts.horizontal_bar(
                    loss_df, profit_col, category_col,
                    "🚨 Loss-Making Segments"
                ),
                use_container_width=True
            )
            st.warning(loss_insight)

# ==================================================
# TAB 3 — SUMMARY
# ==================================================
with tab_summary:
    st.markdown("### 📋 Dataset Health & Overview")
    st.write(f"Rows: {clean_df.shape[0]} | Columns: {clean_df.shape[1]}")
    st.dataframe(clean_df.describe())

# ==================================================
# AI INSIGHTS (FIXED VISIBILITY)
# ==================================================
if enable_ai and st.button("🧠 Generate AI Business Insights"):
    with st.spinner("🧠 Analyzing and generating insights..."):
        insight_ai = InsightGenerator(model="phi")

        analysis_summary = {
            "date_present": bool(date_col),
            "sales_present": bool(sales_col),
            "profit_present": bool(profit_col),
            "top_category": clean_df[category_col].mode()[0] if category_col else None,
            "total_sales": float(clean_df[sales_col].sum()) if sales_col else None,
            "total_profit": float(clean_df[profit_col].sum()) if profit_col else None
        }

        insights = insight_ai.generate_insights(analysis_summary)

    st.markdown("### 🧠 AI-Generated Business Insights")

    # ✅ CLEAR & READABLE TEXT BLOCK
    st.markdown(
        f"""
        <div style="
            background-color:#1e1e1e;
            padding:24px;
            border-radius:14px;
            border-left:6px solid #4CAF50;
            box-shadow:0 6px 14px rgba(0,0,0,0.4);
        ">
            <div style="
                color:#f5f5f5;
                font-size:16px;
                line-height:1.7;
                font-family: 'Segoe UI', Arial, sans-serif;
                white-space:pre-wrap;
            ">
            {insights}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ==================================================
    # PDF EXPORT
    # ==================================================
    if st.button("📄 Export Business Report (PDF)"):
        kpis = {
            "Total Sales": clean_df[sales_col].sum() if sales_col else "N/A",
            "Total Profit": clean_df[profit_col].sum() if profit_col else "N/A",
            "Total Records": clean_df.shape[0]
        }

        generate_pdf_report("business_report.pdf", insights, kpis)

        with open("business_report.pdf", "rb") as f:
            st.download_button(
                "⬇️ Download PDF Report",
                f,
                file_name="business_report.pdf",
                mime="application/pdf"
            )
