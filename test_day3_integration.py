
from pathlib import Path

from src.data_ingestion.loader import DataLoader

from src.analytics.trends import TrendAnalyzer
from src.analytics.anomalies import AnomalyDetector
from src.analytics.ranking import ChannelRanker


# Prepare output directory
Path("output").mkdir(exist_ok=True)


# -----------------------------------
# 1. LOAD DAILY MARKETING DATA
# -----------------------------------

loader = DataLoader("data")

daily = loader.load_dataset("channel_daily")

print("\nDAILY DATA LOADED:", len(daily))


# -----------------------------------
# 2. WEEKLY TREND ANALYSIS
# -----------------------------------

trend_engine = TrendAnalyzer()

weekly = trend_engine.weekly_trends(daily)

print("\nWEEKLY MARKETING TRENDS")
print("=" * 80)

print(
    weekly[
        [
            "date",
            "channel",
            "spend",
            "conversions",
            "ROAS",
            "spend_change_pct",
            "ROAS_change_pct"
        ]
    ].tail(12).to_string(index=False)
)


# -----------------------------------
# 3. MONTHLY TREND ANALYSIS
# -----------------------------------

monthly = trend_engine.monthly_trends(daily)

print("\nMONTHLY MARKETING TRENDS")
print("=" * 80)

print(
    monthly[
        [
            "date",
            "channel",
            "spend",
            "revenue",
            "ROAS",
            "revenue_change_pct"
        ]
    ].to_string(index=False)
)


# -----------------------------------
# 4. ANOMALY DETECTION
# -----------------------------------

detector = AnomalyDetector(
    window=4,
    threshold=2
)

anomalies = detector.detect(weekly)

anomalies.to_csv(
    "output/anomalies.csv",
    index=False
)

print("\nANOMALY DETECTION")
print("=" * 80)

print(anomalies.to_string(index=False))

print("\nAnomalies saved successfully.")


# -----------------------------------
# 5. CHANNEL PERFORMANCE RANKING
# -----------------------------------

campaigns = loader.load_dataset("campaigns")

ranker = ChannelRanker()

ranking = ranker.rank_channels(campaigns)

print("\nCHANNEL PERFORMANCE RANKING")
print("=" * 80)

print(
    ranking[
        [
            "channel",
            "spend",
            "revenue",
            "ROAS",
            "ROI",
            "spend_share_pct",
            "revenue_share_pct",
            "budget_efficiency",
            "roas_rank"
        ]
    ].to_string(index=False)
)

print("\nBEST CHANNEL:", ranker.get_best_channel(ranking))

print("WORST CHANNEL:", ranker.get_worst_channel(ranking))


# -----------------------------------
# 6. SAVE RESULTS
# -----------------------------------

weekly.to_csv(
    "output/weekly_trends.csv",
    index=False
)

monthly.to_csv(
    "output/monthly_trends.csv",
    index=False
)

ranking.to_csv(
    "output/channel_ranking.csv",
    index=False
)


print("\n" + "=" * 80)
print("DAY 3 INTEGRATION COMPLETED SUCCESSFULLY!")
print("=" * 80)
