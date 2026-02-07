import plotly.express as px
import pandas as pd

class ChartBuilder:
    def __init__(self, theme="plotly"):
        self.theme = theme

    # ----------------------------------
    # Common layout styling (used by all)
    # ----------------------------------
    def _style(self, fig):
        fig.update_layout(
            title_font_size=20,
            font=dict(size=14),
            hovermode="x unified",
            margin=dict(l=40, r=40, t=60, b=40),
        )
        return fig

    # ----------------------------------
    # 1️⃣ Line Chart (Trends)
    # ----------------------------------
    def line_chart(self, df: pd.DataFrame, x: str, y: str, title: str):
        fig = px.line(
            df,
            x=x,
            y=y,
            markers=True,
            title=title,
            template=self.theme
        )
        fig.update_layout(xaxis_title=x, yaxis_title=y)
        return self._style(fig)

    # ----------------------------------
    # 2️⃣ Bar Chart (Category comparison)
    # ----------------------------------
    def bar_chart(self, df: pd.DataFrame, x: str, y: str, title: str):
        fig = px.bar(
            df,
            x=x,
            y=y,
            text_auto=".2s",
            title=title,
            template=self.theme
        )
        fig.update_layout(xaxis_title=x, yaxis_title=y)
        return self._style(fig)

    # ----------------------------------
    # 3️⃣ Horizontal Bar (Top / Bottom)
    # ----------------------------------
    def horizontal_bar(self, df: pd.DataFrame, x: str, y: str, title: str):
        fig = px.bar(
            df,
            x=x,
            y=y,
            orientation="h",
            text_auto=".2s",
            title=title,
            template=self.theme
        )
        fig.update_layout(xaxis_title=x, yaxis_title=y)
        return self._style(fig)

    # ----------------------------------
    # 4️⃣ Heatmap (Correlation / Drivers)
    # ----------------------------------
    def heatmap(self, corr_df: pd.DataFrame, title: str):
        fig = px.imshow(
            corr_df,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="RdBu",
            title=title,
            template=self.theme
        )
        return self._style(fig)

    # ----------------------------------
    # 5️⃣ KPI Cards (Top Metrics)
    # ----------------------------------
    def kpi_cards(self, metrics: dict):
        """
        Metrics format:
        {
            "Total Sales": 120000,
            "Total Profit": 35000,
            "Top Region": "North"
        }
        """
        cards = []
        for k, v in metrics.items():
            cards.append({"label": k, "value": v})
        return cards

    # ----------------------------------
    # 6️⃣ Auto Chart Conclusion (NEW 🔥)
    # ----------------------------------
    def chart_conclusion(self, df: pd.DataFrame, metric_col: str):
        if df is None or df.empty or metric_col not in df.columns:
            return "ℹ️ Not enough data to generate insight."

        start = df[metric_col].iloc[0]
        end = df[metric_col].iloc[-1]

        if end > start:
            return "📈 Overall upward trend observed, indicating positive business momentum."
        elif end < start:
            return "📉 Downward trend detected, which may require business intervention."
        else:
            return "➖ Performance remains stable with no significant change."
