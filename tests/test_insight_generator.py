
import pandas as pd
import pytest

from src.genai.insight_generator import InsightGenerator


class FakeResponse:
    def __init__(self, content):
        self.content = content


class FakeLLM:
    def __init__(self, response="Mock marketing report"):
        self.response = response
        self.last_prompt = None
        self.call_count = 0

    def invoke(self, prompt):
        self.last_prompt = prompt
        self.call_count += 1
        return FakeResponse(self.response)


@pytest.fixture
def sample_data():
    ranking = pd.DataFrame({
        "channel": ["Google Ads", "Meta", "Email"],
        "spend": [20000, 15000, 5000],
        "revenue": [100000, 45000, 30000],
        "ROAS": [5.0, 3.0, 6.0],
        "ROI": [400.0, 200.0, 500.0],
        "CPA": [100.0, 150.0, 50.0],
        "CTR": [2.5, 3.5, 4.0],
        "budget_efficiency": [10.0, -5.0, 20.0]
    })

    trends = pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-04",
            "2026-01-11",
            "2026-01-18"
        ]),
        "channel": ["Google Ads", "Google Ads", "Email"],
        "spend": [5000, 5200, 1000],
        "conversions": [50, 52, 20],
        "ROAS": [4.5, 5.0, 6.0],
        "ROI": [350.0, 400.0, 500.0],
        "CPA": [100.0, 100.0, 50.0]
    })

    anomalies = pd.DataFrame({
        "channel": ["Meta"],
        "date": pd.to_datetime(["2026-01-18"]),
        "metric": ["CPA"],
        "actual_value": [300.0],
        "direction": ["Above expected"]
    })

    return ranking, trends, anomalies


def test_generate_report_success(sample_data):
    fake_llm = FakeLLM("Marketing performance is positive.")

    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, anomalies = sample_data

    result = generator.generate_report(
        ranking,
        trends,
        anomalies
    )

    assert result["report"] == "Marketing performance is positive."
    assert fake_llm.call_count == 1


def test_report_contains_context(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, anomalies = sample_data

    result = generator.generate_report(
        ranking,
        trends,
        anomalies
    )

    context = result["context"]

    assert context["total_channels"] == 3
    assert context["total_anomalies"] == 1


def test_prompt_contains_report_sections(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, anomalies = sample_data

    result = generator.generate_report(
        ranking,
        trends,
        anomalies
    )

    prompt = generator.build_prompt(result["context"])

    assert "Executive Summary" in prompt
    assert "What Worked" in prompt
    assert "What Failed" in prompt
    assert "Anomaly Insights" in prompt
    assert "Strategic Recommendations" in prompt


def test_empty_anomalies_are_allowed(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, _ = sample_data

    empty_anomalies = pd.DataFrame(columns=[
        "channel",
        "date",
        "metric",
        "actual_value",
        "direction"
    ])

    result = generator.generate_report(
        ranking,
        trends,
        empty_anomalies
    )

    assert result["context"]["total_anomalies"] == 0


def test_empty_ranking_rejected(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    _, trends, anomalies = sample_data

    with pytest.raises(ValueError, match="Channel ranking data is empty"):
        generator.generate_report(
            pd.DataFrame(),
            trends,
            anomalies
        )


def test_empty_trends_rejected(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    ranking, _, anomalies = sample_data

    with pytest.raises(ValueError, match="Weekly trends data is empty"):
        generator.generate_report(
            ranking,
            pd.DataFrame(),
            anomalies
        )


def test_missing_ranking_column_rejected(sample_data):
    fake_llm = FakeLLM()
    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, anomalies = sample_data

    ranking = ranking.drop(columns=["ROAS"])

    with pytest.raises(ValueError, match="Channel ranking is missing columns"):
        generator.generate_report(
            ranking,
            trends,
            anomalies
        )


def test_empty_llm_response_rejected(sample_data):
    fake_llm = FakeLLM("   ")
    generator = InsightGenerator(llm=fake_llm)

    ranking, trends, anomalies = sample_data

    with pytest.raises(ValueError, match="empty report"):
        generator.generate_report(
            ranking,
            trends,
            anomalies
        )
