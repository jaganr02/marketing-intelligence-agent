
import pandas as pd

from src.analytics.metrics import MarketingMetrics


class TrendAnalyzer:
    """Calculate weekly and monthly marketing trends."""

    BASE_METRICS = [
        "spend",
        "impressions",
        "clicks",
        "conversions",
        "revenue"
    ]

    TREND_METRICS = [
        "spend",
        "clicks",
        "conversions",
        "revenue",
        "CTR",
        "CPC",
        "CPA",
        "ROAS"
    ]

    def __init__(self):
        self.metrics_engine = MarketingMetrics()

    def prepare_data(self, df):
        required = ["date", "channel"] + self.BASE_METRICS

        missing = [col for col in required if col not in df.columns]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        if df.empty:
            raise ValueError("Input dataset is empty")

        df = df.copy()

        df["date"] = pd.to_datetime(df["date"], errors="raise")

        for col in self.BASE_METRICS:
            df[col] = pd.to_numeric(df[col], errors="raise")

        if df[required].isna().any().any():
            raise ValueError("Missing values found in dataset")

        if (df[self.BASE_METRICS] < 0).any().any():
            raise ValueError("Negative values are not allowed")

        return df

    def aggregate_data(self, df, frequency):
        df = self.prepare_data(df)

        df = df.set_index("date")

        aggregated = (
            df.groupby("channel")[self.BASE_METRICS]
            .resample(frequency)
            .sum()
            .reset_index()
        )

        aggregated = self.metrics_engine.calculate_metrics(aggregated)

        return aggregated

    def calculate_changes(self, df):
        df = df.sort_values(["channel", "date"]).copy()

        for metric in self.TREND_METRICS:
            df[f"{metric}_change_pct"] = (
                df.groupby("channel")[metric]
                .pct_change(fill_method=None) * 100
            )

        return df

    def weekly_trends(self, df):
        """Calculate week-over-week changes."""

        weekly = self.aggregate_data(df, "W-SUN")

        return self.calculate_changes(weekly)

    def monthly_trends(self, df):
        """Calculate month-over-month changes."""

        monthly = self.aggregate_data(df, "MS")

        return self.calculate_changes(monthly)
