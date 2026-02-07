import pandas as pd
import numpy as np

class DataPreprocessor:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.report = {}

    def preprocess(self):
        # ==============================
        # 1️⃣ Remove duplicate rows
        # ==============================
        before = len(self.df)
        self.df.drop_duplicates(inplace=True)
        self.report["duplicates_removed"] = before - len(self.df)

        # ==============================
        # 2️⃣ Process each column
        # ==============================
        for col in self.df.columns:
            series = self.df[col]

            # ---------- Try NUMERIC ----------
            numeric = (
                series.astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("$", "", regex=False)
                .str.strip()
            )
            numeric = pd.to_numeric(numeric, errors="coerce")

            if numeric.notna().mean() > 0.6:
                # Handle missing numeric values
                if numeric.isna().sum() > 0:
                    fill_value = numeric.median()
                    if pd.isna(fill_value):
                        fill_value = 0.0
                    numeric.fillna(fill_value, inplace=True)
                    self.report[f"{col}_missing_filled"] = float(fill_value)

                # ---------- Outlier detection (IQR) ----------
                Q1 = numeric.quantile(0.25)
                Q3 = numeric.quantile(0.75)
                IQR = Q3 - Q1

                lower = Q1 - 1.5 * IQR
                upper = Q3 + 1.5 * IQR

                outliers = ((numeric < lower) | (numeric > upper)).sum()
                numeric = numeric.clip(lower, upper)

                self.df[col] = numeric
                self.report[f"{col}_type"] = "numeric"
                self.report[f"{col}_outliers_capped"] = int(outliers)
                continue

            # ---------- Try DATETIME ----------
            datetime = pd.to_datetime(series, errors="coerce", infer_datetime_format=True)
            if datetime.notna().mean() > 0.6:
                self.df[col] = datetime
                self.report[f"{col}_type"] = "datetime"
                continue

            # ---------- Else CATEGORICAL ----------
            self.df[col] = series.astype(str).replace("nan", np.nan)

            if self.df[col].isna().sum() > 0:
                mode = self.df[col].mode()
                fill_value = mode[0] if not mode.empty else "Unknown"
                self.df[col].fillna(fill_value, inplace=True)
                self.report[f"{col}_missing_filled"] = fill_value

            self.report[f"{col}_type"] = "categorical"

        return self.df, self.report
