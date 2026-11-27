
import pandas as pd
import pytest

from src.analytics.anomalies import AnomalyDetector


@pytest.fixture
def weekly_data():

    values = [100, 102, 98, 101, 100, 300, 105, 103]

    return pd.DataFrame({
        "date": pd.date_range(
            "2026-01-04",
            periods=len(values),
            freq="W-SUN"
        ),
        "channel": ["Google Ads"] * len(values),
        "spend": values,
        "clicks": [100] * 8,
        "conversions": [20] * 8,
        "CPA": values,
        "ROAS": [3.0] * 8
    })


@pytest.fixture
def detector():
    return AnomalyDetector(window=4, threshold=2)


def test_anomaly_detected(weekly_data, detector):

    result = detector.detect(weekly_data)

    assert not result.empty

    assert (
        (result["metric"] == "spend")
        & (result["date"] == pd.Timestamp("2026-02-08"))
    ).any()


def test_anomaly_direction(weekly_data, detector):

    result = detector.detect(weekly_data)

    spend_anomalies = result[
        (result["metric"] == "spend")
        & (result["date"] == pd.Timestamp("2026-02-08"))
    ]

    assert len(spend_anomalies) == 1

    assert spend_anomalies.iloc[0]["direction"] == "Above expected"


def test_no_anomaly_in_constant_data(detector):

    df = pd.DataFrame({
        "date": pd.date_range(
            "2026-01-04",
            periods=8,
            freq="W-SUN"
        ),
        "channel": ["Google Ads"] * 8,
        "spend": [100] * 8,
        "clicks": [100] * 8,
        "conversions": [20] * 8,
        "CPA": [5] * 8,
        "ROAS": [3] * 8
    })

    result = detector.detect(df)

    assert result.empty


def test_insufficient_history(detector):

    df = pd.DataFrame({
        "date": pd.date_range(
            "2026-01-04",
            periods=3,
            freq="W-SUN"
        ),
        "channel": ["Google Ads"] * 3,
        "spend": [100, 100, 300],
        "clicks": [100] * 3,
        "conversions": [20] * 3,
        "CPA": [5] * 3,
        "ROAS": [3] * 3
    })

    result = detector.detect(df)

    assert result.empty


def test_empty_data_rejected(detector):

    with pytest.raises(ValueError):
        detector.detect(pd.DataFrame())


def test_missing_column_rejected(detector):

    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "channel": ["Google Ads"]
    })

    with pytest.raises(ValueError):
        detector.detect(df)
