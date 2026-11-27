
import pandas as pd
import pytest

from src.analytics.trends import TrendAnalyzer


@pytest.fixture
def sample_daily():

    dates = pd.date_range(
        "2026-01-05",
        periods=42,
        freq="D"
    )

    return pd.DataFrame({
        "date": dates,
        "channel": ["Google Ads"] * 42,
        "spend": [100] * 42,
        "impressions": [1000] * 42,
        "clicks": [100] * 42,
        "conversions": [10] * 42,
        "revenue": [500] * 42
    })


@pytest.fixture
def analyzer():
    return TrendAnalyzer()


def test_weekly_trends(sample_daily, analyzer):

    result = analyzer.weekly_trends(sample_daily)

    assert len(result) == 6
    assert "spend_change_pct" in result.columns


def test_weekly_change(sample_daily, analyzer):

    result = analyzer.weekly_trends(sample_daily)

    assert pd.isna(result.iloc[0]["spend_change_pct"])

    assert result.iloc[1]["spend_change_pct"] == pytest.approx(0)


def test_monthly_trends(sample_daily, analyzer):

    result = analyzer.monthly_trends(sample_daily)

    assert len(result) == 2
    assert "revenue_change_pct" in result.columns


def test_trend_metrics_exist(sample_daily, analyzer):

    result = analyzer.weekly_trends(sample_daily)

    assert "CTR" in result.columns
    assert "CPC" in result.columns
    assert "CPA" in result.columns
    assert "ROAS" in result.columns


def test_empty_data_rejected(analyzer):

    with pytest.raises(ValueError):
        analyzer.weekly_trends(pd.DataFrame())


def test_missing_column_rejected(analyzer):

    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "channel": ["Google Ads"]
    })

    with pytest.raises(ValueError):
        analyzer.weekly_trends(df)
