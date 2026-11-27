
import numpy as np
import pandas as pd


class MarketingMetrics:

    """
    Computes marketing performance metrics.
    """

    REQUIRED_COLUMNS = [
        "spend",
        "impressions",
        "clicks",
        "conversions",
        "revenue"
    ]

    @staticmethod
    def safe_divide(numerator, denominator):

        """
        Avoid division-by-zero errors.
        Undefined results are represented as NaN.
        """

        numerator = np.asarray(numerator, dtype=float)
        denominator = np.asarray(denominator, dtype=float)

        result = np.full(
            np.broadcast_shapes(
                numerator.shape,
                denominator.shape
            ),
            np.nan,
            dtype=float
        )

        np.divide(
            numerator,
            denominator,
            out=result,
            where=denominator != 0
        )

        return result

    def calculate_metrics(
        self,
        df,
        avg_revenue_per_customer=None,
        avg_customer_lifespan=None
    ):

        """
        Calculate marketing KPIs for each row.
        """

        missing = [
            col for col in self.REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        if df.empty:
            raise ValueError("Input dataset is empty")

        df = df.copy()

        numeric_columns = self.REQUIRED_COLUMNS

        for col in numeric_columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="raise"
            )

        if df[numeric_columns].isna().any().any():
            raise ValueError(
                "Marketing metrics contain missing values"
            )

        if (df[numeric_columns] < 0).any().any():
            raise ValueError(
                "Marketing metrics cannot be negative"
            )

        # 1. CTR
        df["CTR"] = (
            self.safe_divide(
                df["clicks"],
                df["impressions"]
            ) * 100
        )

        # 2. CPC
        df["CPC"] = self.safe_divide(
            df["spend"],
            df["clicks"]
        )

        # 3. CPM
        df["CPM"] = (
            self.safe_divide(
                df["spend"],
                df["impressions"]
            ) * 1000
        )

        # 4. CPA
        df["CPA"] = self.safe_divide(
            df["spend"],
            df["conversions"]
        )

        # 5. ROAS
        df["ROAS"] = self.safe_divide(
            df["revenue"],
            df["spend"]
        )

        # 6. ROI
        df["ROI"] = (
            self.safe_divide(
                df["revenue"] - df["spend"],
                df["spend"]
            ) * 100
        )

        # 7. CAC
        # Use new_customers when available.
        # Otherwise use conversions as a proxy.

        if "new_customers" in df.columns:

            customers = pd.to_numeric(
                df["new_customers"],
                errors="raise"
            )

            if customers.isna().any() or (customers < 0).any():
                raise ValueError(
                    "new_customers must be non-negative and non-null"
                )

        else:
            customers = df["conversions"]

        df["CAC"] = self.safe_divide(
            df["spend"],
            customers
        )

        # 8. LTV
        # Calculate only when real inputs are supplied.

        if (
            avg_revenue_per_customer is not None
            and avg_customer_lifespan is not None
        ):

            if avg_revenue_per_customer < 0 or avg_customer_lifespan < 0:
                raise ValueError(
                    "LTV inputs cannot be negative"
                )

            df["LTV"] = (
                avg_revenue_per_customer
                * avg_customer_lifespan
            )

        else:
            df["LTV"] = np.nan

        return df
