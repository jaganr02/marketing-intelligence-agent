
import pandas as pd


def calculate_portfolio_kpis(ranking):
    """
    Calculate portfolio-level KPIs from channel ranking data.
    Ratios are calculated from total amounts, not averaged
    across channel-level ratios.
    """

    required = ["spend", "revenue"]

    missing = [
        column for column in required
        if column not in ranking.columns
    ]

    if missing:
        raise ValueError(f"Missing KPI columns: {missing}")

    if ranking.empty:
        raise ValueError("Ranking data is empty")

    spend = pd.to_numeric(
        ranking["spend"], errors="raise"
    ).sum()

    revenue = pd.to_numeric(
        ranking["revenue"], errors="raise"
    ).sum()

    if pd.isna(spend) or pd.isna(revenue):
        raise ValueError("KPI data contains missing values")

    if spend < 0 or revenue < 0:
        raise ValueError("Negative KPI values are not allowed")

    roas = revenue / spend if spend > 0 else float("nan")

    roi = (
        ((revenue - spend) / spend) * 100
        if spend > 0
        else float("nan")
    )

    return {
        "total_spend": float(spend),
        "total_revenue": float(revenue),
        "roas": float(roas),
        "roi": float(roi),
        "total_channels": int(
            ranking["channel"].nunique()
        ) if "channel" in ranking.columns else 0
    }
