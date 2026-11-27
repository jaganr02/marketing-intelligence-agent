
import pandas as pd

from src.analytics.metrics import MarketingMetrics


class ChannelRanker:
    """Rank marketing channels by performance."""

    REQUIRED_COLUMNS = [
        "channel",
        "spend",
        "impressions",
        "clicks",
        "conversions",
        "revenue"
    ]

    def __init__(self):
        self.metrics_engine = MarketingMetrics()

    def rank_channels(self, df):

        missing = [
            col for col in self.REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        if df.empty:
            raise ValueError("Input dataset is empty")

        df = df.copy()

        numeric_columns = [
            "spend",
            "impressions",
            "clicks",
            "conversions",
            "revenue"
        ]

        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors="raise")

        if df[["channel", *numeric_columns]].isna().any().any():
            raise ValueError("Missing numeric values")

        if (df[numeric_columns] < 0).any().any():
            raise ValueError("Negative values are not allowed")

        # Aggregate campaign results by channel
        result = (
            df.groupby("channel", as_index=False)[numeric_columns]
            .sum()
        )

        # Calculate channel-level marketing metrics
        result = self.metrics_engine.calculate_metrics(result)

        total_spend = result["spend"].sum()
        total_revenue = result["revenue"].sum()

        if total_spend > 0:
            result["spend_share_pct"] = (
                result["spend"] / total_spend * 100
            )
        else:
            result["spend_share_pct"] = float("nan")

        if total_revenue > 0:
            result["revenue_share_pct"] = (
                result["revenue"] / total_revenue * 100
            )
        else:
            result["revenue_share_pct"] = float("nan")

        # Positive = channel generates more revenue share
        # than its allocated spend share
        result["budget_efficiency"] = (
            result["revenue_share_pct"]
            - result["spend_share_pct"]
        )

        result["roas_rank"] = (
            result["ROAS"]
            .rank(ascending=False, method="min")
            .astype("Int64")
        )

        result = result.sort_values(
            ["ROAS", "channel"],
            ascending=[False, True],
            na_position="last"
        ).reset_index(drop=True)

        return result

    def get_best_channel(self, ranking):

        valid = ranking.dropna(subset=["ROAS"])

        if valid.empty:
            return None

        return valid.iloc[0]["channel"]

    def get_worst_channel(self, ranking):

        valid = ranking.dropna(subset=["ROAS"])

        if valid.empty:
            return None

        return valid.iloc[-1]["channel"]
