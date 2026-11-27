
from pathlib import Path

import pandas as pd

from src.genai.insight_generator import InsightGenerator


def main():
    output_dir = Path("output")

    ranking_path = output_dir / "channel_ranking.csv"
    trends_path = output_dir / "weekly_trends.csv"
    anomalies_path = output_dir / "anomalies.csv"

    required_files = [
        ranking_path,
        trends_path,
        anomalies_path
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required Day 3 file not found: {file_path}"
            )

    print("\nLoading Day 3 analytics results...")

    ranking = pd.read_csv(ranking_path)
    trends = pd.read_csv(trends_path)
    anomalies = pd.read_csv(anomalies_path)

    print(f"Channels loaded: {len(ranking)}")
    print(f"Weekly trend records: {len(trends)}")
    print(f"Anomalies detected: {len(anomalies)}")

    print("\nConnecting to Groq LLM...")

    generator = InsightGenerator()

    print("Generating marketing intelligence report...")

    result = generator.generate_report(
        channel_ranking=ranking,
        weekly_trends=trends,
        anomalies=anomalies
    )

    report_path = output_dir / "genai_marketing_report.md"

    report_path.write_text(
        result["report"],
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("GENAI MARKETING REPORT")
    print("=" * 60)

    print(result["report"])

    print("\n" + "=" * 60)
    print(f"Report saved successfully: {report_path}")
    print("DAY 4 COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
