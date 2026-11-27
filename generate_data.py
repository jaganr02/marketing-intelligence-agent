
import numpy as np
import pandas as pd
from pathlib import Path

# Reproducible sample data
np.random.seed(42)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

CHANNELS = ["Google Ads", "Meta", "LinkedIn", "Email"]


# -------------------------------------------------
# 1. CAMPAIGNS DATASET - 500 CAMPAIGNS
# -------------------------------------------------

def generate_campaigns():

    records = []

    for i in range(500):

        channel = np.random.choice(CHANNELS)

        spend = np.random.uniform(500, 15000)
        impressions = np.random.randint(10000, 200000)
        clicks = int(impressions * np.random.uniform(0.01, 0.12))
        conversions = max(1, int(clicks * np.random.uniform(0.02, 0.15)))

        revenue = conversions * np.random.uniform(50, 300)

        # Inject channel-specific patterns
        if channel == "Google Ads":
            spend *= 1.3

        if channel == "Meta":
            clicks = int(impressions * np.random.uniform(0.07, 0.12))
            conversions = max(1, int(clicks * 0.025))
            revenue = conversions * 65

        # Inject a CPA anomaly
        if i == 100:
            conversions = max(1, conversions // 8)
            revenue = conversions * 100

        start_date = pd.Timestamp.today().normalize() - pd.Timedelta(
            days=int(np.random.randint(1, 84))
        )

        end_date = start_date + pd.Timedelta(
            days=int(np.random.randint(7, 30))
        )

        records.append({
            "campaign_id": f"CMP{i+1:04d}",
            "name": f"Campaign_{i+1}",
            "channel": channel,
            "start_date": start_date.date(),
            "end_date": end_date.date(),
            "spend": round(spend, 2),
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "revenue": round(revenue, 2)
        })

    df = pd.DataFrame(records)

    df.to_csv(DATA_DIR / "campaigns.csv", index=False)

    return df


# -------------------------------------------------
# 2. DAILY CHANNEL DATA - 12 WEEKS
# -------------------------------------------------

def generate_channel_daily():

    records = []

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=84,
        freq="D"
    )

    for channel in CHANNELS:

        for date in dates:

            impressions = np.random.randint(5000, 30000)
            clicks = int(impressions * np.random.uniform(0.02, 0.10))
            conversions = max(1, int(clicks * np.random.uniform(0.03, 0.12)))

            spend = np.random.uniform(100, 1500)
            revenue = conversions * np.random.uniform(50, 250)

            records.append({
                "date": date.date(),
                "channel": channel,
                "spend": round(spend, 2),
                "impressions": impressions,
                "clicks": clicks,
                "conversions": conversions,
                "revenue": round(revenue, 2)
            })

    df = pd.DataFrame(records)

    df.to_csv(DATA_DIR / "channel_daily.csv", index=False)

    return df


# -------------------------------------------------
# 3. AUDIENCE SEGMENTS DATA
# -------------------------------------------------

def generate_audience_segments():

    records = []

    segments = ["Students", "Professionals", "Business Owners",
                "Entrepreneurs", "Freelancers"]

    for i in range(100):

        records.append({
            "segment_id": f"SEG{i+1:03d}",
            "segment_name": np.random.choice(segments),
            "age": np.random.randint(18, 60),
            "gender": np.random.choice(["Male", "Female", "Other"]),
            "device": np.random.choice(["Mobile", "Desktop", "Tablet"]),
            "visits": np.random.randint(1, 50),
            "purchases": np.random.randint(0, 10),
            "avg_order_value": round(np.random.uniform(100, 5000), 2)
        })

    df = pd.DataFrame(records)

    df.to_csv(DATA_DIR / "audience_segments.csv", index=False)

    return df


# -------------------------------------------------
# 4. COMPETITORS DATA
# -------------------------------------------------

def generate_competitors():

    records = []

    for i in range(10):

        records.append({
            "competitor_id": f"COMP{i+1:03d}",
            "competitor_name": f"Competitor_{i+1}",
            "ad_spend": round(np.random.uniform(10000, 100000), 2),
            "share_of_voice": round(np.random.uniform(5, 35), 2),
            "primary_channel": np.random.choice(CHANNELS)
        })

    df = pd.DataFrame(records)

    df.to_csv(DATA_DIR / "competitors.csv", index=False)

    return df


# -------------------------------------------------
# MAIN EXECUTION
# -------------------------------------------------

if __name__ == "__main__":

    campaigns = generate_campaigns()
    daily = generate_channel_daily()
    audience = generate_audience_segments()
    competitors = generate_competitors()

    print("\nDATASET GENERATION COMPLETED")
    print("--------------------------------")

    print("Campaigns:", len(campaigns))
    print("Daily records:", len(daily))
    print("Audience records:", len(audience))
    print("Competitors:", len(competitors))

    print("\nAll CSV files saved inside data/")
