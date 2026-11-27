
import pandas as pd
import pytest

from src.analytics.metrics import MarketingMetrics


@pytest.fixture
def sample_data():

    return pd.DataFrame({
        "spend": [10000],
        "impressions": [100000],
        "clicks": [5000],
        "conversions": [200],
        "revenue": [50000]
    })


@pytest.fixture
def engine():
    return MarketingMetrics()


def test_ctr(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["CTR"].iloc[0] == pytest.approx(5.0)


def test_cpc(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["CPC"].iloc[0] == pytest.approx(2.0)


def test_cpm(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["CPM"].iloc[0] == pytest.approx(100.0)


def test_cpa(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["CPA"].iloc[0] == pytest.approx(50.0)


def test_roas(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["ROAS"].iloc[0] == pytest.approx(5.0)


def test_roi(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["ROI"].iloc[0] == pytest.approx(400.0)


def test_cac_uses_conversion_proxy(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert result["CAC"].iloc[0] == pytest.approx(50.0)


def test_cac_uses_new_customers(sample_data, engine):

    sample_data["new_customers"] = [100]

    result = engine.calculate_metrics(sample_data)

    assert result["CAC"].iloc[0] == pytest.approx(100.0)


def test_ltv_when_inputs_available(sample_data, engine):

    result = engine.calculate_metrics(
        sample_data,
        avg_revenue_per_customer=500,
        avg_customer_lifespan=3
    )

    assert result["LTV"].iloc[0] == pytest.approx(1500.0)


def test_ltv_unavailable_without_inputs(sample_data, engine):

    result = engine.calculate_metrics(sample_data)

    assert pd.isna(result["LTV"].iloc[0])


def test_zero_denominator(sample_data, engine):

    sample_data.loc[0, "impressions"] = 0
    sample_data.loc[0, "clicks"] = 0
    sample_data.loc[0, "spend"] = 0
    sample_data.loc[0, "conversions"] = 0

    result = engine.calculate_metrics(sample_data)

    assert pd.isna(result["CTR"].iloc[0])
    assert pd.isna(result["CPC"].iloc[0])
    assert pd.isna(result["CPM"].iloc[0])
    assert pd.isna(result["CPA"].iloc[0])
    assert pd.isna(result["ROAS"].iloc[0])
    assert pd.isna(result["ROI"].iloc[0])
    assert pd.isna(result["CAC"].iloc[0])


def test_negative_values_rejected(sample_data, engine):

    sample_data.loc[0, "spend"] = -100

    with pytest.raises(ValueError):
        engine.calculate_metrics(sample_data)


def test_missing_column_rejected(engine):

    df = pd.DataFrame({
        "spend": [10000],
        "clicks": [5000]
    })

    with pytest.raises(ValueError):
        engine.calculate_metrics(df)
