
import pandas as pd


class AnomalyDetector:
    """Detect unusual weekly marketing performance."""

    MONITORED_METRICS = [
        "spend",
        "clicks",
        "conversions",
        "CPA",
        "ROAS"
    ]

    def __init__(self, window=4, threshold=2):

        if window < 2:
            raise ValueError("Window must be at least 2")

        if threshold <= 0:
            raise ValueError("Threshold must be positive")

        self.window = window
        self.threshold = threshold

    def detect(self, weekly_df):

        required = [
            "date",
            "channel",
            *self.MONITORED_METRICS
        ]

        missing = [
            col for col in required
            if col not in weekly_df.columns
        ]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        if weekly_df.empty:
            raise ValueError("Weekly data is empty")

        df = weekly_df.copy()

        df["date"] = pd.to_datetime(
            df["date"],
            errors="raise"
        )

        for metric in self.MONITORED_METRICS:
            df[metric] = pd.to_numeric(
                df[metric],
                errors="raise"
            )

        if df[["channel", *self.MONITORED_METRICS]].isna().any().any():
            raise ValueError("Missing anomaly detection values")

        if (df[self.MONITORED_METRICS] < 0).any().any():
            raise ValueError("Negative values are not allowed")

        anomalies = []

        df = df.sort_values(["channel", "date"])

        for channel, group in df.groupby("channel"):

            group = group.copy()

            for metric in self.MONITORED_METRICS:

                values = group[metric]

                # Previous four completed observations
                rolling_mean = (
                    values.shift(1)
                    .rolling(
                        window=self.window,
                        min_periods=self.window
                    )
                    .mean()
                )

                rolling_std = (
                    values.shift(1)
                    .rolling(
                        window=self.window,
                        min_periods=self.window
                    )
                    .std(ddof=0)
                )

                upper_limit = (
                    rolling_mean
                    + self.threshold * rolling_std
                )

                lower_limit = (
                    rolling_mean
                    - self.threshold * rolling_std
                )

                for index in group.index:

                    if pd.isna(rolling_mean.loc[index]):
                        continue

                    actual = values.loc[index]

                    if actual > upper_limit.loc[index]:
                        direction = "Above expected"

                    elif actual < lower_limit.loc[index]:
                        direction = "Below expected"

                    else:
                        continue

                    anomalies.append({
                        "channel": channel,
                        "date": group.loc[index, "date"],
                        "metric": metric,
                        "actual_value": actual,
                        "rolling_mean": rolling_mean.loc[index],
                        "rolling_std": rolling_std.loc[index],
                        "upper_limit": upper_limit.loc[index],
                        "lower_limit": lower_limit.loc[index],
                        "direction": direction
                    })

        columns = [
            "channel",
            "date",
            "metric",
            "actual_value",
            "rolling_mean",
            "rolling_std",
            "upper_limit",
            "lower_limit",
            "direction"
        ]

        return pd.DataFrame(anomalies, columns=columns)
