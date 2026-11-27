# Marketing Intelligence Agent 📊

### Automated Marketing Analytics, Performance Monitoring & AI-Powered Insights

Marketing Intelligence Agent is an AI-powered marketing analytics platform that transforms campaign performance data into actionable business insights. It analyzes marketing channels, calculates essential performance metrics, identifies unusual trends, compares channel effectiveness, and generates intelligent marketing reports using Large Language Models (LLMs).

The platform combines Python-based analytics, anomaly detection, interactive visualizations, and Groq-powered AI report generation to help marketing teams make data-driven decisions.

## 🚀 Key Features

- **Marketing Performance Analysis** – Analyze campaign performance across Google Ads, Meta, LinkedIn, and Email.
- **Marketing KPI Calculation** – Calculate CTR, CPC, CPM, CPA, ROI, ROAS, CAC, and LTV.
- **Trend Analysis** – Monitor weekly and monthly marketing performance.
- **Anomaly Detection** – Identify unusual changes in spending, clicks, conversions, CPA, and ROAS using rolling statistical analysis.
- **Channel Performance Ranking** – Compare marketing channels based on ROAS, ROI, and budget efficiency.
- **AI-Powered Insights** – Generate executive summaries, performance observations, and strategic recommendations using Groq LLM.
- **Interactive Dashboard** – Explore marketing analytics through an interactive Streamlit dashboard.
- **AI Report Generation** – Generate and download marketing intelligence reports in Markdown format.

## 🧠 Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning / Analytics | Scikit-learn, Statistical Analysis |
| Generative AI | Groq API, LLM |
| Dashboard | Streamlit |
| Data Visualization | Plotly |
| Environment Management | Python Virtual Environment |
| Testing | Pytest |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
marketing-intelligence-agent/
│
├── data/
│   ├── campaigns.csv
│   ├── channel_daily.csv
│   ├── audience_segments.csv
│   └── competitors.csv
│
├── output/
│   ├── anomalies.csv
│   ├── channel_ranking.csv
│   ├── weekly_trends.csv
│   ├── monthly_trends.csv
│   └── genai_marketing_report.md
│
├── src/
│   ├── analytics/
│   │   ├── metrics.py
│   │   ├── trends.py
│   │   ├── anomalies.py
│   │   └── ranking.py
│   │
│   ├── data_ingestion/
│   │   └── loader.py
│   │
│   ├── genai/
│   │   ├── llm_client.py
│   │   └── insight_generator.py
│   │
│   ├── dashboard/
│   │   ├── components.py
│   │   ├── data_service.py
│   │   ├── overview.py
│   │   ├── analysis.py
│   │   └── anomaly_analysis.py
│   │
│   ├── intelligence/
│   ├── reporting/
│   └── utils/
│
├── tests/
├── generate_data.py
├── test_day3_integration.py
├── generate_day4_report.py
├── streamlit_app.py
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/marketing-intelligence-agent.git
cd marketing-intelligence-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model_name
```

Get your API key from [Groq Console](https://console.groq.com/).

**Important:** Never upload your `.env` file or expose your API key publicly.

### 5. Generate Dataset

```bash
python generate_data.py
```

### 6. Run Analytics Pipeline

```bash
python test_day3_integration.py
```

### 7. Generate AI Marketing Report

```bash
python generate_day4_report.py
```

### 8. Launch the Dashboard

```bash
streamlit run streamlit_app.py
```

The dashboard will open in your browser.

## 📈 Marketing Metrics

| Metric | Meaning |
|---|---|
| CTR | Click-Through Rate |
| CPC | Cost Per Click |
| CPM | Cost Per 1,000 Impressions |
| CPA | Cost Per Acquisition |
| ROI | Return on Investment |
| ROAS | Return on Ad Spend |
| CAC | Customer Acquisition Cost |
| LTV | Customer Lifetime Value |

These metrics help evaluate advertising effectiveness, campaign profitability, customer acquisition efficiency, and long-term marketing performance.

## 🧪 Testing

Run the automated test suite:

```bash
pytest -q
```

**Current test result: 89 tests passed.**

## 📊 Dashboard Modules

1. **Overview** – Marketing KPIs and overall channel performance.
2. **Channel Deep-Dive** – Detailed channel comparisons.
3. **Trend Analysis** – Weekly and monthly performance trends.
4. **Anomaly Monitor** – Unusual marketing performance detection.
5. **AI Reports** – Generate and download AI-powered marketing reports.

## 🔮 Future Enhancements

- Integration with live Google Ads and Meta Marketing APIs.
- Real-time marketing performance monitoring.
- Advanced customer segmentation.
- Predictive campaign performance forecasting.
- Competitor intelligence and market research.
- Automated marketing alerts and recommendations.
- PDF report generation.

## 👨‍💻 Author

**R JAGAN**

B.Tech – Artificial Intelligence and Data Science

Interested in Generative AI, Agentic AI, Data Analytics, and building intelligent real-world applications.

- GitHub: [jaganr02](https://github.com/jaganr02)
- Portfolio: [Personal Portfolio](https://jagan-r-portfolio.vercel.app/)

---

⭐ If you find this project interesting, consider giving the repository a star!

**Built with Python, Generative AI, and Data Analytics.**