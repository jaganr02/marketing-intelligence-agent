
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")


def test_all_files_exist():

    files = [
        "campaigns.csv",
        "channel_daily.csv",
        "audience_segments.csv",
        "competitors.csv"
    ]

    for file in files:
        assert (DATA_DIR / file).exists(), f"{file} missing"


def test_campaign_count():

    df = pd.read_csv(DATA_DIR / "campaigns.csv")

    assert len(df) == 500


def test_daily_data_count():

    df = pd.read_csv(DATA_DIR / "channel_daily.csv")

    assert len(df) == 336


def test_required_campaign_columns():

    df = pd.read_csv(DATA_DIR / "campaigns.csv")

    required = [
        "campaign_id",
        "name",
        "channel",
        "spend",
        "impressions",
        "clicks",
        "conversions",
        "revenue"
    ]

    for column in required:
        assert column in df.columns


def test_no_negative_values():

    df = pd.read_csv(DATA_DIR / "campaigns.csv")

    for column in [
        "spend",
        "impressions",
        "clicks",
        "conversions",
        "revenue"
    ]:
        assert (df[column] >= 0).all()


def test_all_channels_present():

    df = pd.read_csv(DATA_DIR / "campaigns.csv")

    assert set(df["channel"]) == {
        "Google Ads",
        "Meta",
        "LinkedIn",
        "Email"
    }
