import pandas as pd

class BusinessAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    # --------------------------------------------------
    # 1️⃣ SALES TREND OVER TIME (SAFE & GENERIC)
    # --------------------------------------------------
    def sales_trend(self, date_col: str, sales_col: str):
        if date_col not in self.df.columns or sales_col not in self.df.columns:
            return None, "❌ Date or Sales column not found."

        df = self.df.copy()

        # ✅ FORCE datetime conversion
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

        # Remove invalid dates
        df = df.dropna(subset=[date_col])

        if df.empty:
            return None, "⚠️ No valid date values available for trend analysis."

        # ✅ SAFE monthly aggregation
        trend = (
            df
            .set_index(date_col)
            .resample("M")[sales_col]
            .sum()
            .reset_index()
        )

        # Insight
        if len(trend) >= 2:
            change = trend[sales_col].iloc[-1] - trend[sales_col].iloc[0]
            if change > 0:
                insight = "📈 Sales show an overall upward trend, indicating business growth."
            elif change < 0:
                insight = "📉 Sales show a downward trend, indicating potential business concerns."
            else:
                insight = "➖ Sales remain stable with no significant change."
        else:
            insight = "ℹ️ Not enough data points to determine sales trend."

        return trend, insight

    # --------------------------------------------------
    # 2️⃣ PROFIT / LOSS SUMMARY
    # --------------------------------------------------
    def profit_loss_summary(self, profit_col: str):
        if profit_col not in self.df.columns:
            return None, "⚠️ Profit column not found. Profit analysis skipped."

        total_profit = self.df[profit_col].sum()
        profit_rows = (self.df[profit_col] > 0).sum()
        loss_rows = (self.df[profit_col] < 0).sum()

        insight = (
            "💰 Overall business is profitable."
            if total_profit > 0
            else "🚨 Overall business is running at a loss."
        )

        summary = {
            "total_profit": total_profit,
            "profit_records": profit_rows,
            "loss_records": loss_rows
        }

        return summary, insight

    # --------------------------------------------------
    # 3️⃣ CATEGORY / REGION PERFORMANCE
    # --------------------------------------------------
    def category_performance(
        self,
        category_col: str,
        sales_col: str,
        profit_col: str | None = None
    ):
        if category_col not in self.df.columns or sales_col not in self.df.columns:
            return None, "❌ Required columns not found for category analysis."

        agg_cols = [sales_col]
        if profit_col and profit_col in self.df.columns:
            agg_cols.append(profit_col)

        perf = (
            self.df
            .groupby(category_col)[agg_cols]
            .sum()
            .reset_index()
            .sort_values(by=sales_col, ascending=False)
        )

        if perf.empty:
            return None, "⚠️ No data available for category analysis."

        top = perf.iloc[0][category_col]
        bottom = perf.iloc[-1][category_col]

        insight = (
            f"🏆 {top} is the top-performing category, "
            f"while {bottom} requires improvement."
        )

        return perf, insight

    # --------------------------------------------------
    # 4️⃣ LOSS-MAKING SEGMENTS
    # --------------------------------------------------
    def loss_segments(self, category_col: str, profit_col: str):
        if category_col not in self.df.columns or profit_col not in self.df.columns:
            return None, "⚠️ Loss segment analysis not possible."

        loss_df = self.df[self.df[profit_col] < 0]

        if loss_df.empty:
            return None, "✅ No loss-making segments detected."

        loss_summary = (
            loss_df
            .groupby(category_col)[profit_col]
            .sum()
            .reset_index()
            .sort_values(by=profit_col)
        )

        worst = loss_summary.iloc[0][category_col]
        insight = f"🚨 {worst} is the highest loss-making segment."

        return loss_summary, insight

    # --------------------------------------------------
    # 5️⃣ CORRELATION / DRIVER ANALYSIS
    # --------------------------------------------------
    def correlation_analysis(self):
        numeric_df = self.df.select_dtypes(include=["int64", "float64"])

        if numeric_df.shape[1] < 2:
            return None, "⚠️ Not enough numeric columns for correlation analysis."

        corr = numeric_df.corr()

        insight = (
            "🔗 Correlation analysis highlights relationships between numeric factors "
            "that may be driving business performance."
        )

        return corr, insight
