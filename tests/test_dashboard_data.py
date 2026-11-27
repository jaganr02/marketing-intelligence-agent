
import pandas as pd
import pytest

from src.dashboard.data_service import DashboardDataService


@pytest.fixture
def dashboard_files(tmp_path):

    pd.DataFrame({
        "channel": ["Google Ads", "Meta"],
        "spend": [1000, 2000],
        "revenue": [5000, 4000],
        "ROAS": [5.0, 2.0],
        "ROI": [400.0, 100.0]
    }).to_csv(
        tmp_path / "channel_ranking.csv",
        index=False
    )

    trend_data = pd.DataFrame({
        "date": ["2026-01-04", "2026-01-11"],
        "channel": ["Google Ads", "Meta"],
        "spend": [1000, 2000],
        "revenue": [5000, 4000],
        "ROAS": [5.0, 2.0]
    })

    trend_data.to_csv(
        tmp_path / "weekly_trends.csv",
        index=False
    )

    trend_data.to_csv(
        tmp_path / "monthly_trends.csv",
        index=False
    )

    pd.DataFrame(columns=[
        "channel",
        "date",
        "metric",
        "actual_value",
        "direction"
    ]).to_csv(
        tmp_path / "anomalies.csv",
        index=False
    )

    (tmp_path / "genai_marketing_report.md").write_text(
        "# Marketing Report\nTest report",
        encoding="utf-8"
    )

    return tmp_path


def test_load_ranking(dashboard_files):
    service = DashboardDataService(dashboard_files)

    df = service.load_ranking()

    assert len(df) == 2
    assert "ROAS" in df.columns


def test_load_weekly_trends(dashboard_files):
    service = DashboardDataService(dashboard_files)

    df = service.load_weekly_trends()

    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["date"])


def test_load_monthly_trends(dashboard_files):
    service = DashboardDataService(dashboard_files)

    df = service.load_monthly_trends()

    assert len(df) == 2
    assert "channel" in df.columns


def test_load_empty_anomalies(dashboard_files):
    service = DashboardDataService(dashboard_files)

    df = service.load_anomalies()

    assert df.empty


def test_load_ai_report(dashboard_files):
    service = DashboardDataService(dashboard_files)

    report = service.load_ai_report()

    assert "Marketing Report" in report


def test_load_all(dashboard_files):
    service = DashboardDataService(dashboard_files)

    data = service.load_all()

    assert len(data["ranking"]) == 2
    assert len(data["weekly"]) == 2
    assert "ai_report" in data


def test_missing_file_rejected(tmp_path):
    service = DashboardDataService(tmp_path)

    with pytest.raises(FileNotFoundError):
        service.load_ranking()


def test_missing_column_rejected(tmp_path):
    pd.DataFrame({
        "channel": ["Google Ads"],
        "spend": [1000]
    }).to_csv(
        tmp_path / "channel_ranking.csv",
        index=False
    )

    service = DashboardDataService(tmp_path)

    with pytest.raises(ValueError, match="missing columns"):
        service.load_ranking()
