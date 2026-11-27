
from pathlib import Path

import pandas as pd


class DashboardDataService:
    """
    Loads and validates analytics outputs for the dashboard.
    """

    def __init__(self, output_dir="output"):
        self.output_dir = Path(output_dir)

    def _load_csv(self, filename):
        file_path = self.output_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dashboard data file not found: {file_path}"
            )

        return pd.read_csv(file_path)

    def _validate_columns(self, dataframe, required, name):
        missing = [
            column for column in required
            if column not in dataframe.columns
        ]

        if missing:
            raise ValueError(
                f"{name} is missing columns: {missing}"
            )

    def load_ranking(self):
        df = self._load_csv("channel_ranking.csv")

        required = [
            "channel",
            "spend",
            "revenue",
            "ROAS",
            "ROI"
        ]

        self._validate_columns(df, required, "Channel ranking")

        if df.empty:
            raise ValueError("Channel ranking data is empty")

        return df

    def load_weekly_trends(self):
        df = self._load_csv("weekly_trends.csv")

        required = [
            "date",
            "channel",
            "spend",
            "revenue",
            "ROAS"
        ]

        self._validate_columns(df, required, "Weekly trends")

        if df.empty:
            raise ValueError("Weekly trends data is empty")

        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="raise")

        return df

    def load_monthly_trends(self):
        df = self._load_csv("monthly_trends.csv")

        required = [
            "date",
            "channel",
            "spend",
            "revenue",
            "ROAS"
        ]

        self._validate_columns(df, required, "Monthly trends")

        if df.empty:
            raise ValueError("Monthly trends data is empty")

        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="raise")

        return df

    def load_anomalies(self):
        df = self._load_csv("anomalies.csv")

        required = [
            "channel",
            "date",
            "metric",
            "actual_value",
            "direction"
        ]

        self._validate_columns(df, required, "Anomalies")

        df = df.copy()

        if not df.empty:
            df["date"] = pd.to_datetime(
                df["date"],
                errors="raise"
            )

        return df

    def load_ai_report(self):
        file_path = self.output_dir / "genai_marketing_report.md"

        if not file_path.exists():
            raise FileNotFoundError(
                f"AI report not found: {file_path}"
            )

        return file_path.read_text(encoding="utf-8")

    def load_all(self):
        """
        Load all dashboard datasets together.
        """

        return {
            "ranking": self.load_ranking(),
            "weekly": self.load_weekly_trends(),
            "monthly": self.load_monthly_trends(),
            "anomalies": self.load_anomalies(),
            "ai_report": self.load_ai_report()
        }
