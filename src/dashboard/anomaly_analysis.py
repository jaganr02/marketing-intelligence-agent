
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "channel",
    "date",
    "metric",
    "actual_value",
    "rolling_mean",
    "rolling_std",
    "upper_limit",
    "lower_limit",
    "direction",
]

ANOMALY_COLUMNS = REQUIRED_COLUMNS + [
    "z_score",
    "deviation_pct",
    "severity",
]


def prepare_anomaly_data(dataframe):
    """
    Validate anomaly data and add severity and deviation fields.
    Does not modify the original dataframe.
    """

    if dataframe is None:
        raise ValueError("Anomaly dataset cannot be None")

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing:
        raise ValueError(f"Missing anomaly columns: {missing}")

    df = dataframe.copy()

    if df.empty:
        for column in ["z_score", "deviation_pct", "severity"]:
            df[column] = pd.Series(dtype="object")

        return df

    df["date"] = pd.to_datetime(df["date"], errors="raise")

    numeric_columns = [
        "actual_value",
        "rolling_mean",
        "rolling_std",
        "upper_limit",
        "lower_limit",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="raise")

    if df[["channel", "metric", "direction"]].isna().any().any():
        raise ValueError("Missing anomaly identification values")

    if df[numeric_columns].isna().any().any():
        raise ValueError("Missing numeric anomaly values")

    if (df["rolling_std"] < 0).any():
        raise ValueError("Rolling standard deviation cannot be negative")

    deviation = df["actual_value"] - df["rolling_mean"]

    # Calculate standardized deviation.
    df["z_score"] = np.where(
        df["rolling_std"] > 0,
        deviation.abs() / df["rolling_std"],
        np.where(deviation.abs() > 0, np.inf, 0.0),
    )

    # Percentage deviation from rolling mean.
    df["deviation_pct"] = np.where(
        df["rolling_mean"] != 0,
        (deviation / df["rolling_mean"].abs()) * 100,
        np.where(deviation != 0, np.nan, 0.0),
    )

    # Severity is based on distance from the rolling mean.
    df["severity"] = np.select(
        [
            df["z_score"] >= 3,
            df["z_score"] >= 2,
        ],
        [
            "Critical",
            "Warning",
        ],
        default="Informational",
    )

    return df


def filter_anomalies(
    dataframe,
    channels=None,
    metrics=None,
    directions=None,
    severities=None,
    start_date=None,
    end_date=None,
):
    """
    Filter prepared anomaly records.
    """

    df = dataframe.copy()

    if channels:
        df = df[df["channel"].isin(channels)]

    if metrics:
        df = df[df["metric"].isin(metrics)]

    if directions:
        df = df[df["direction"].isin(directions)]

    if severities:
        df = df[df["severity"].isin(severities)]

    if start_date is not None:
        df = df[df["date"].dt.date >= pd.Timestamp(start_date).date()]

    if end_date is not None:
        df = df[df["date"].dt.date <= pd.Timestamp(end_date).date()]

    return df.sort_values(
        "date",
        ascending=False,
    ).reset_index(drop=True)


def summarize_anomalies(dataframe):
    """
    Generate summary statistics for the selected anomaly records.
    """

    if dataframe is None:
        raise ValueError("Anomaly dataset cannot be None")

    if "severity" not in dataframe.columns:
        raise ValueError("Severity column is missing")

    return {
        "total": int(len(dataframe)),
        "critical": int(
            (dataframe["severity"] == "Critical").sum()
        ),
        "warning": int(
            (dataframe["severity"] == "Warning").sum()
        ),
        "informational": int(
            (dataframe["severity"] == "Informational").sum()
        ),
        "affected_channels": int(
            dataframe["channel"].nunique()
        ),
        "affected_metrics": int(
            dataframe["metric"].nunique()
        ),
    }
