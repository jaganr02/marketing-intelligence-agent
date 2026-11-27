
import pandas as pd
import pytest

from src.dashboard.analysis import (
    calculate_channel_summary,
    prepare_trend_data
)



@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-04",
            "2026-01-11",
            "2026-01-04",
            "2026-01-11"
        ]),
        "channel": [
            "Google Ads",
            "Google Ads",
            "Meta",
            "Meta"
        ],
        "spend": [1000, 1200, 2000, 1800],
        "revenue": [5000, 6000, 4000, 4500],
        "impressions": [10000, 12000, 20000, 18000],
        "clicks": [500, 600, 1000, 900],
        "conversions": [50, 60, 40, 45],
        "ROAS": [5.0, 5.0, 2.0, 2.5]
    })



def test_channel_summary_count(sample_data):
    result = calculate_channel_summary(sample_data)

    assert len(result) == 2


def test_channel_summary_roas(sample_data):
    result = calculate_channel_summary(sample_data)

    google = result[
        result["channel"] == "Google Ads"
    ].iloc[0]

    assert google["ROAS"] == pytest.approx(5.0)


def test_channel_summary_contains_metrics(sample_data):
    result = calculate_channel_summary(sample_data)

    assert "ROI" in result.columns
    assert "CPC" in result.columns
    assert "CPA" in result.columns
    assert "CTR" in result.columns


def test_channel_summary_empty_rejected():
    with pytest.raises(ValueError, match="empty"):
        calculate_channel_summary(
            pd.DataFrame(columns=["channel", "spend", "revenue"])
        )


def test_channel_summary_missing_column(sample_data):
    data = sample_data.drop(columns=["revenue"])

    with pytest.raises(ValueError, match="Missing columns"):
        calculate_channel_summary(data)


def test_prepare_trend_data_channel_filter(sample_data):
    result = prepare_trend_data(
        sample_data,
        "ROAS",
        selected_channels=["Google Ads"]
    )

    assert result["channel"].unique().tolist() == ["Google Ads"]


def test_prepare_trend_data_date_filter(sample_data):
    result = prepare_trend_data(
        sample_data,
        "revenue",
        start_date=pd.Timestamp("2026-01-11").date(),
        end_date=pd.Timestamp("2026-01-11").date()
    )

    assert len(result) == 2


def test_prepare_trend_data_missing_metric(sample_data):
    with pytest.raises(ValueError, match="Missing trend columns"):
        prepare_trend_data(sample_data, "UNKNOWN_METRIC")
