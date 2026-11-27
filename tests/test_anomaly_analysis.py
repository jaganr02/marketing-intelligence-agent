
import pandas as pd
import pytest

from src.dashboard.anomaly_analysis import (
    prepare_anomaly_data,
    filter_anomalies,
    summarize_anomalies,
)



@pytest.fixture
def sample_anomalies():
    return pd.DataFrame({
        "channel": [
            "Google Ads",
            "Meta",
            "Email",
            "LinkedIn",
        ],
        "date": pd.to_datetime([
            "2026-11-01",
            "2026-11-08",
            "2026-11-15",
            "2026-11-22",
        ]),
        "metric": [
            "spend",
            "CPA",
            "ROAS",
            "clicks",
        ],
        "actual_value": [300, 160, 2, 250],
        "rolling_mean": [100, 100, 10, 100],
        "rolling_std": [50, 24, 6, 100],
        "upper_limit": [200, 148, 22, 300],
        "lower_limit": [0, 52, -2, -100],
        "direction": [
            "Above expected",
            "Above expected",
            "Below expected",
            "Above expected",
        ],
    })


def test_prepare_adds_severity(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert "severity" in result.columns
    assert len(result) == 4


def test_critical_severity(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert result.iloc[0]["severity"] == "Critical"


def test_warning_severity(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert result.iloc[1]["severity"] == "Warning"


def test_informational_severity(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert result.iloc[2]["severity"] == "Informational"


def test_z_score_calculation(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert result.iloc[0]["z_score"] == pytest.approx(4.0)


def test_deviation_percentage(sample_anomalies):
    result = prepare_anomaly_data(sample_anomalies)

    assert result.iloc[0]["deviation_pct"] == pytest.approx(200.0)


def test_filter_by_channel(sample_anomalies):
    prepared = prepare_anomaly_data(sample_anomalies)

    result = filter_anomalies(
        prepared,
        channels=["Google Ads"],
    )

    assert len(result) == 1
    assert result.iloc[0]["channel"] == "Google Ads"


def test_filter_by_severity(sample_anomalies):
    prepared = prepare_anomaly_data(sample_anomalies)

    result = filter_anomalies(
        prepared,
        severities=["Critical"],
    )

    assert len(result) == 1
    assert result.iloc[0]["severity"] == "Critical"


def test_filter_by_date(sample_anomalies):
    prepared = prepare_anomaly_data(sample_anomalies)

    result = filter_anomalies(
        prepared,
        start_date="2026-11-08",
        end_date="2026-11-15",
    )

    assert len(result) == 2


def test_summary_counts(sample_anomalies):
    prepared = prepare_anomaly_data(sample_anomalies)

    result = summarize_anomalies(prepared)

    assert result["total"] == 4
    assert result["critical"] == 1
    assert result["warning"] == 1
    assert result["informational"] == 2
    assert result["affected_channels"] == 4


def test_empty_dataframe():
    empty = pd.DataFrame(columns=[
        "channel",
        "date",
        "metric",
        "actual_value",
        "rolling_mean",
        "rolling_std",
        "upper_limit",
        "lower_limit",
        "direction",
    ])

    result = prepare_anomaly_data(empty)

    assert result.empty
    assert "severity" in result.columns


def test_missing_columns_rejected():
    invalid = pd.DataFrame({
        "channel": ["Google Ads"],
        "date": ["2026-11-01"],
    })

    with pytest.raises(ValueError, match="Missing anomaly columns"):
        prepare_anomaly_data(invalid)


def test_negative_standard_deviation_rejected(sample_anomalies):
    sample_anomalies.loc[0, "rolling_std"] = -5

    with pytest.raises(ValueError, match="standard deviation"):
        prepare_anomaly_data(sample_anomalies)


def test_none_input_rejected():
    with pytest.raises(ValueError, match="cannot be None"):
        prepare_anomaly_data(None)
