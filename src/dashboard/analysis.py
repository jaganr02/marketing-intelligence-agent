
import pandas as pd


def calculate_channel_summary(dataframe):
    """
    Calculate channel-level performance from daily or weekly data.
    Ratios are calculated from aggregated totals.
    """

    required = ["channel", "spend", "revenue"]

    missing = [
        col for col in required
        if col not in dataframe.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if dataframe.empty:
        raise ValueError("Channel analysis data is empty")

    df = dataframe.copy()

    numeric_columns = [
        col for col in [
            "spend",
            "revenue",
            "impressions",
            "clicks",
            "conversions"
        ]
        if col in df.columns
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="raise")

    if df[numeric_columns].isna().any().any():
        raise ValueError("Missing numeric values in channel data")

    if (df[numeric_columns] < 0).any().any():
        raise ValueError("Negative values are not allowed")

    summary = (
        df.groupby("channel", as_index=False)[numeric_columns]
        .sum()
    )

    summary["ROAS"] = (
        summary["revenue"] / summary["spend"]
    ).where(summary["spend"] > 0)

    summary["ROI"] = (
        (summary["revenue"] - summary["spend"])
        / summary["spend"] * 100
    ).where(summary["spend"] > 0)

    if "clicks" in summary.columns:
        summary["CPC"] = (
            summary["spend"] / summary["clicks"]
        ).where(summary["clicks"] > 0)

    if "conversions" in summary.columns:
        summary["CPA"] = (
            summary["spend"] / summary["conversions"]
        ).where(summary["conversions"] > 0)

    if {"clicks", "impressions"}.issubset(summary.columns):
        summary["CTR"] = (
            summary["clicks"] / summary["impressions"] * 100
        ).where(summary["impressions"] > 0)

    return summary.sort_values(
        "ROAS",
        ascending=False,
        na_position="last"
    ).reset_index(drop=True)


def prepare_trend_data(
    dataframe,
    metric,
    selected_channels=None,
    start_date=None,
    end_date=None
):
    """
    Validate and filter trend data for charting.
    """

    required = ["date", "channel", metric]

    missing = [
        col for col in required
        if col not in dataframe.columns
    ]

    if missing:
        raise ValueError(f"Missing trend columns: {missing}")

    if dataframe.empty:
        raise ValueError("Trend data is empty")

    df = dataframe.copy()

    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df[metric] = pd.to_numeric(df[metric], errors="raise")

    if df[[metric, "channel", "date"]].isna().any().any():
        raise ValueError("Missing values in trend data")

    if selected_channels is not None:
        df = df[df["channel"].isin(selected_channels)]

    if start_date is not None:
        df = df[df["date"].dt.date >= start_date]

    if end_date is not None:
        df = df[df["date"].dt.date <= end_date]

    return df.sort_values("date").reset_index(drop=True)
