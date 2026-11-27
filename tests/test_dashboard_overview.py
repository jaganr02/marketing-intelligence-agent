
import pandas as pd
import pytest

from src.dashboard.overview import calculate_portfolio_kpis


def test_portfolio_kpis():
    df = pd.DataFrame({
        "channel": ["Google Ads", "Meta"],
        "spend": [1000, 2000],
        "revenue": [5000, 4000]
    })

    result = calculate_portfolio_kpis(df)

    assert result["total_spend"] == 3000
    assert result["total_revenue"] == 9000
    assert result["roas"] == 3
    assert result["roi"] == 200
    assert result["total_channels"] == 2


def test_zero_spend():
    df = pd.DataFrame({
        "channel": ["Email"],
        "spend": [0],
        "revenue": [100]
    })

    result = calculate_portfolio_kpis(df)

    assert pd.isna(result["roas"])
    assert pd.isna(result["roi"])


def test_empty_dataframe_rejected():
    df = pd.DataFrame(columns=["spend", "revenue"])

    with pytest.raises(ValueError, match="empty"):
        calculate_portfolio_kpis(df)


def test_missing_column_rejected():
    df = pd.DataFrame({
        "spend": [1000]
    })

    with pytest.raises(ValueError, match="Missing KPI columns"):
        calculate_portfolio_kpis(df)


def test_negative_values_rejected():
    df = pd.DataFrame({
        "channel": ["Meta"],
        "spend": [-100],
        "revenue": [500]
    })

    with pytest.raises(ValueError, match="Negative"):
        calculate_portfolio_kpis(df)
