
import pandas as pd
import pytest

from src.analytics.ranking import ChannelRanker


@pytest.fixture
def sample_channels():

    return pd.DataFrame({
        "channel": [
            "Google Ads",
            "Meta",
            "LinkedIn",
            "Email"
        ],
        "spend": [20000, 15000, 10000, 5000],
        "impressions": [100000, 200000, 50000, 25000],
        "clicks": [5000, 10000, 1000, 2000],
        "conversions": [200, 150, 50, 100],
        "revenue": [100000, 45000, 20000, 30000]
    })


@pytest.fixture
def ranker():
    return ChannelRanker()


def test_channel_count(sample_channels, ranker):

    result = ranker.rank_channels(sample_channels)

    assert len(result) == 4


def test_best_channel(sample_channels, ranker):

    result = ranker.rank_channels(sample_channels)

    assert ranker.get_best_channel(result) == "Email"


def test_worst_channel(sample_channels, ranker):

    result = ranker.rank_channels(sample_channels)

    assert ranker.get_worst_channel(result) == "LinkedIn"


def test_roas_ranking(sample_channels, ranker):

    result = ranker.rank_channels(sample_channels)

    assert result.iloc[0]["ROAS"] == pytest.approx(6.0)
    assert result.iloc[0]["roas_rank"] == 1


def test_budget_efficiency(sample_channels, ranker):

    result = ranker.rank_channels(sample_channels)

    email = result[
        result["channel"] == "Email"
    ].iloc[0]

    expected = (30000 / 195000 * 100) - 10

    assert email["budget_efficiency"] == pytest.approx(expected)


def test_empty_data_rejected(ranker):

    with pytest.raises(ValueError):
        ranker.rank_channels(pd.DataFrame())


def test_missing_columns_rejected(ranker):

    df = pd.DataFrame({
        "channel": ["Google Ads"],
        "spend": [1000]
    })

    with pytest.raises(ValueError):
        ranker.rank_channels(df)
