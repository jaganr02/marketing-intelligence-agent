
import pandas as pd
from pathlib import Path


class DataLoader:
    """
    Loads and validates marketing datasets.
    """

    REQUIRED_COLUMNS = {
        "campaigns": [
            "campaign_id",
            "name",
            "channel",
            "spend",
            "impressions",
            "clicks",
            "conversions",
            "revenue"
        ],

        "channel_daily": [
            "date",
            "channel",
            "spend",
            "impressions",
            "clicks",
            "conversions",
            "revenue"
        ],

        "audience_segments": [
            "segment_id",
            "segment_name",
            "age",
            "gender",
            "device",
            "visits",
            "purchases",
            "avg_order_value"
        ],

        "competitors": [
            "competitor_id",
            "competitor_name",
            "ad_spend",
            "share_of_voice",
            "primary_channel"
        ]
    }

    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)

    def load_csv(self, filename):
        """
        Load a CSV file.
        """

        file_path = self.data_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        if df.empty:
            raise ValueError(
                f"Dataset is empty: {filename}"
            )

        return df

    def validate_dataset(self, df, dataset_type):
        """
        Validate required columns.
        """

        if dataset_type not in self.REQUIRED_COLUMNS:
            raise ValueError(
                f"Unknown dataset type: {dataset_type}"
            )

        required = self.REQUIRED_COLUMNS[dataset_type]

        missing_columns = [
            col for col in required
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing columns: {missing_columns}"
            )

        if df.empty:
            raise ValueError("Dataset cannot be empty")

        return True

    def load_dataset(self, dataset_type):
        """
        Load and validate a predefined dataset.
        """

        if dataset_type not in self.REQUIRED_COLUMNS:
            raise ValueError(
                f"Unknown dataset type: {dataset_type}"
            )

        filename = f"{dataset_type}.csv"

        df = self.load_csv(filename)

        self.validate_dataset(df, dataset_type)

        return df

    def load_all_datasets(self):
        """
        Load all four marketing datasets.
        """

        datasets = {}

        for dataset_type in self.REQUIRED_COLUMNS:

            datasets[dataset_type] = (
                self.load_dataset(dataset_type)
            )

        return datasets
