
from src.data_ingestion.loader import DataLoader
from src.analytics.metrics import MarketingMetrics

# Load campaign dataset
loader = DataLoader("data")
campaigns = loader.load_dataset("campaigns")

# Calculate metrics
engine = MarketingMetrics()
result = engine.calculate_metrics(campaigns)

# Display important results
columns = [
    "campaign_id",
    "channel",
    "spend",
    "revenue",
    "CTR",
    "CPC",
    "CPM",
    "CPA",
    "ROAS",
    "ROI",
    "CAC",
    "LTV"
]

print("\nMARKETING PERFORMANCE RESULTS")
print("=" * 80)

print(result[columns].head(10).to_string(index=False))

print("\nAVERAGE METRICS")
print(result[["CTR", "CPC", "CPM", "CPA", "ROAS", "ROI", "CAC"]].mean())

print("\nTotal campaigns processed:", len(result))
