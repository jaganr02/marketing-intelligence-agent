from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.data_service import DashboardDataService
from src.dashboard.components import (
    load_custom_css,
    render_brand,
    render_page_header,
    render_kpi_card,
    render_section_title,
    format_currency,
    format_percentage,
)
from src.dashboard.overview import calculate_portfolio_kpis
from src.dashboard.analysis import (
    calculate_channel_summary,
    prepare_trend_data,
)
from src.dashboard.anomaly_analysis import (
    prepare_anomaly_data,
    filter_anomalies,
    summarize_anomalies,
)
from src.genai.insight_generator import InsightGenerator


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Marketing Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_custom_css()


# ==========================================================
# 2. LOAD DASHBOARD DATA
# ==========================================================

@st.cache_data
def load_dashboard_data():
    service = DashboardDataService()
    return service.load_all()


try:
    data = load_dashboard_data()

    ranking = data["ranking"].copy()
    weekly = data["weekly"].copy()
    monthly = data["monthly"].copy()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.info(
        "Please run the Day 3 integration script and "
        "Day 4 report generator before launching the dashboard."
    )
    st.stop()


# ==========================================================
# 3. SIDEBAR NAVIGATION
# ==========================================================

render_brand()

st.sidebar.markdown("---")
st.sidebar.markdown("**WORKSPACE**")

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Channel Deep-Dive",
        "Trend Analysis",
        "Anomaly Monitor",
        "AI Reports",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("DATA CONTROLS")


# ==========================================================
# 4. SIDEBAR FILTERS
# ==========================================================

channels = sorted(
    ranking["channel"].dropna().unique().tolist()
)

selected_channels = st.sidebar.multiselect(
    "Marketing channels",
    channels,
    default=channels,
)

if weekly.empty:
    st.error("Weekly trend data is empty.")
    st.stop()

minimum_date = weekly["date"].min().date()
maximum_date = weekly["date"].max().date()

selected_dates = st.sidebar.date_input(
    "Reporting period",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
)

if isinstance(selected_dates, (tuple, list)):
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
    elif len(selected_dates) == 1:
        start_date = selected_dates[0]
        end_date = selected_dates[0]
    else:
        start_date = minimum_date
        end_date = maximum_date
else:
    start_date = selected_dates
    end_date = selected_dates


# ==========================================================
# 5. FILTER DATA
# ==========================================================

filtered_ranking = ranking[
    ranking["channel"].isin(selected_channels)
].copy()

filtered_weekly = weekly[
    (weekly["channel"].isin(selected_channels))
    & (weekly["date"].dt.date >= start_date)
    & (weekly["date"].dt.date <= end_date)
].copy()

if filtered_ranking.empty and selected_page in [
    "Overview",
    "Channel Deep-Dive",
    "Trend Analysis",
]:
    st.warning("Select at least one channel to view performance.")
    st.stop()


# ==========================================================
# 6. OVERVIEW PAGE
# ==========================================================

if selected_page == "Overview":

    render_page_header(
        "Marketing Overview",
        "Monitor marketing performance, channel efficiency "
        "and revenue generation.",
    )

    kpis = calculate_portfolio_kpis(filtered_ranking)

    # KPI CARDS

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_kpi_card(
            "TOTAL SPEND",
            format_currency(kpis["total_spend"]),
            "Combined selected-channel spend",
        )

    with col2:
        render_kpi_card(
            "TOTAL REVENUE",
            format_currency(kpis["total_revenue"]),
            "Combined selected-channel revenue",
        )

    with col3:
        render_kpi_card(
            "PORTFOLIO ROAS",
            (
                f'{kpis["roas"]:.2f}x'
                if pd.notna(kpis["roas"])
                else "N/A"
            ),
            "Revenue divided by spend",
        )

    with col4:
        render_kpi_card(
            "PORTFOLIO ROI",
            format_percentage(kpis["roi"]),
            "Return on investment",
        )

    # CHANNEL PERFORMANCE

    st.markdown("")
    render_section_title("Channel Performance")

    left, right = st.columns(2)

    # REVENUE BY CHANNEL

    with left:

        channel_chart = px.bar(
            filtered_ranking.sort_values(
                "revenue",
                ascending=True,
            ),
            x="revenue",
            y="channel",
            orientation="h",
            title="Revenue by Marketing Channel",
            labels={
                "revenue": "Revenue",
                "channel": "Channel",
            },
            color="revenue",
            color_continuous_scale=[
                "#BFDBFE",
                "#2563EB",
            ],
        )

        channel_chart.update_layout(
            height=390,
            template="plotly_white",
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(l=15, r=15, t=65, b=20),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
        )

        st.plotly_chart(
            channel_chart,
            use_container_width=True,
        )

    # SPEND VS REVENUE

    with right:

        spend_revenue_chart = px.bar(
            filtered_ranking,
            x="channel",
            y=["spend", "revenue"],
            barmode="group",
            title="Spend vs Revenue",
            labels={
                "value": "Amount",
                "channel": "Channel",
                "variable": "Metric",
            },
            color_discrete_map={
                "spend": "#94A3B8",
                "revenue": "#2563EB",
            },
        )

        spend_revenue_chart.update_layout(
            height=390,
            template="plotly_white",
            margin=dict(l=15, r=15, t=65, b=20),
            legend_title_text="",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
        )

        st.plotly_chart(
            spend_revenue_chart,
            use_container_width=True,
        )

    # WEEKLY ROAS TREND

    render_section_title("Weekly ROAS Trend")

    if filtered_weekly.empty:
        st.info("No weekly data available for the selected filters.")

    elif "ROAS" in filtered_weekly.columns:

        trend_chart = px.line(
            filtered_weekly.sort_values("date"),
            x="date",
            y="ROAS",
            color="channel",
            markers=True,
            title="Weekly Return on Ad Spend",
            labels={
                "date": "Week",
                "ROAS": "ROAS",
                "channel": "Channel",
            },
            color_discrete_sequence=[
                "#2563EB",
                "#16A36A",
                "#D97706",
                "#8B5CF6",
            ],
        )

        trend_chart.update_layout(
            height=420,
            template="plotly_white",
            hovermode="x unified",
            margin=dict(l=15, r=15, t=65, b=20),
            legend_title_text="Channel",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
        )

        st.plotly_chart(
            trend_chart,
            use_container_width=True,
        )

    # CHANNEL RANKING TABLE

    render_section_title("Channel Ranking")

    table_columns = [
        column
        for column in [
            "channel",
            "spend",
            "revenue",
            "ROAS",
            "ROI",
            "CPA",
            "CTR",
        ]
        if column in filtered_ranking.columns
    ]

    display_df = filtered_ranking[table_columns].copy()

    display_df = display_df.rename(
        columns={
            "channel": "Channel",
            "spend": "Spend",
            "revenue": "Revenue",
            "ROAS": "ROAS",
            "ROI": "ROI (%)",
            "CPA": "CPA",
            "CTR": "CTR (%)",
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Portfolio KPIs and channel ranking use full-period "
        "channel ranking data. The date filter applies to weekly trends."
    )


# ==========================================================
# 7. CHANNEL DEEP-DIVE PAGE
# ==========================================================

elif selected_page == "Channel Deep-Dive":

    render_page_header(
        "Channel Deep-Dive",
        "Explore individual marketing channel performance and efficiency.",
    )

    if not selected_channels:
        st.warning("Select at least one channel from the sidebar.")
        st.stop()

    if filtered_weekly.empty:
        st.warning("No weekly data available for the selected period.")
        st.stop()

    selected_channel = st.selectbox(
        "Select Marketing Channel",
        selected_channels,
    )

    channel_data = filtered_weekly[
        filtered_weekly["channel"] == selected_channel
    ].copy()

    if channel_data.empty:
        st.warning("No data available for this channel.")
        st.stop()

    summary = calculate_channel_summary(channel_data)
    channel_kpi = summary.iloc[0]

    render_section_title(
        f"{selected_channel} Performance"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        render_kpi_card(
            "TOTAL SPEND",
            format_currency(channel_kpi["spend"]),
            "Selected reporting period",
        )

    with c2:
        render_kpi_card(
            "TOTAL REVENUE",
            format_currency(channel_kpi["revenue"]),
            "Selected reporting period",
        )

    with c3:
        render_kpi_card(
            "ROAS",
            (
                f'{channel_kpi["ROAS"]:.2f}x'
                if pd.notna(channel_kpi["ROAS"])
                else "N/A"
            ),
            "Revenue divided by spend",
        )

    with c4:
        render_kpi_card(
            "ROI",
            format_percentage(channel_kpi["ROI"]),
            "Return on investment",
        )

    # CHANNEL PERFORMANCE CHART

    render_section_title("Performance Over Time")

    chart_metrics = [
        metric
        for metric in [
            "spend",
            "revenue",
            "ROAS",
            "ROI",
            "CPA",
            "CTR",
        ]
        if metric in channel_data.columns
    ]

    if not chart_metrics:
        st.warning("No performance metrics are available.")
        st.stop()

    selected_metric = st.selectbox(
        "Select Performance Metric",
        chart_metrics,
    )

    channel_chart = px.line(
        channel_data.sort_values("date"),
        x="date",
        y=selected_metric,
        markers=True,
        title=f"{selected_channel} - {selected_metric}",
        labels={
            "date": "Date",
            selected_metric: selected_metric,
        },
    )

    channel_chart.update_traces(
        line=dict(color="#2563EB", width=3),
        marker=dict(size=8),
    )

    channel_chart.update_layout(
        height=420,
        template="plotly_white",
        hovermode="x unified",
        paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
    )

    st.plotly_chart(
        channel_chart,
        use_container_width=True,
    )

    # WEEKLY PERFORMANCE TABLE

    render_section_title("Weekly Performance Details")

    display_columns = [
        col
        for col in [
            "date",
            "spend",
            "revenue",
            "ROAS",
            "ROI",
            "CPA",
            "CTR",
            "conversions",
        ]
        if col in channel_data.columns
    ]

    st.dataframe(
        channel_data[display_columns].sort_values(
            "date",
            ascending=False,
        ),
        use_container_width=True,
        hide_index=True,
    )


# ==========================================================
# 8. TREND ANALYSIS PAGE
# ==========================================================

elif selected_page == "Trend Analysis":

    render_page_header(
        "Trend Analysis",
        "Track marketing performance changes across weeks and months.",
    )

    # WEEKLY / MONTHLY SELECTOR

    period = st.segmented_control(
        "Analysis Period",
        options=["Weekly", "Monthly"],
        default="Weekly",
        selection_mode="single",
        label_visibility="visible",
    )

    # SELECT DATASET BASED ON PERIOD

    if period == "Monthly":
        trend_source = monthly.copy()
    else:
        trend_source = weekly.copy()

    if trend_source.empty:
        st.warning(f"{period} trend data is empty.")
        st.stop()

    # AVAILABLE METRICS

    available_metrics = [
        metric
        for metric in [
            "spend",
            "revenue",
            "ROAS",
            "ROI",
            "CPA",
            "CPC",
            "CTR",
            "conversions",
            "clicks",
        ]
        if metric in trend_source.columns
    ]

    if not available_metrics:
        st.warning("No supported trend metrics are available.")
        st.stop()

    # METRIC AND CHANNEL FILTERS

    metric_col, channel_col = st.columns(2)

    with metric_col:

        selected_trend_metric = st.selectbox(
            "Select Metric",
            available_metrics,
        )

    with channel_col:

        trend_channels = st.multiselect(
            "Compare Channels",
            selected_channels,
            default=selected_channels,
        )

    # PREPARE TREND DATA

    trend_data = prepare_trend_data(
        trend_source,
        selected_trend_metric,
        selected_channels=trend_channels,
        start_date=start_date,
        end_date=end_date,
    )

    if trend_data.empty:
        st.warning("No trend data available for these filters.")
        st.stop()

    # TREND CHART

    render_section_title(
        f"{period} {selected_trend_metric} Performance"
    )

    trend_chart = px.line(
        trend_data,
        x="date",
        y=selected_trend_metric,
        color="channel",
        markers=True,
        labels={
            "date": "Period",
            selected_trend_metric: selected_trend_metric,
            "channel": "Marketing Channel",
        },
        color_discrete_sequence=[
            "#2563EB",
            "#16A36A",
            "#D97706",
            "#8B5CF6",
        ],
    )

    trend_chart.update_layout(
        height=480,
        template="plotly_white",
        hovermode="x unified",
        legend_title_text="Channel",
        paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
    )

    st.plotly_chart(
        trend_chart,
        use_container_width=True,
    )

    # TREND DATA TABLE

    render_section_title("Trend Data")

    trend_table_columns = [
        col
        for col in [
            "date",
            "channel",
            selected_trend_metric,
        ]
        if col in trend_data.columns
    ]

    st.dataframe(
        trend_data[trend_table_columns].sort_values(
            "date",
            ascending=False,
        ),
        use_container_width=True,
        hide_index=True,
    )


# ==========================================================
# 9. ANOMALY MONITOR PAGE
# ==========================================================

elif selected_page == "Anomaly Monitor":

    render_page_header(
        "Anomaly Monitor",
        "Detect, investigate and monitor unusual marketing performance changes.",
    )

    # PREPARE ANOMALY DATA

    raw_anomalies = data["anomalies"]

    try:
        anomaly_data = prepare_anomaly_data(raw_anomalies)
    except (ValueError, TypeError, KeyError) as error:
        st.error(f"Unable to prepare anomaly data: {error}")
        st.stop()

    if anomaly_data.empty:
        st.success("No anomalies are currently available.")
        st.info(
            "The monitor will display detected anomalies "
            "after new analytics results are generated."
        )
        st.stop()

    # ANOMALY FILTERS

    render_section_title("Anomaly Filters")

    filter_col1, filter_col2 = st.columns(2)

    available_anomaly_channels = sorted(
        anomaly_data["channel"].dropna().unique().tolist()
    )
    default_anomaly_channels = [
        channel
        for channel in selected_channels
        if channel in available_anomaly_channels
    ]

    available_anomaly_metrics = sorted(
        anomaly_data["metric"].dropna().unique().tolist()
    )
    available_anomaly_directions = sorted(
        anomaly_data["direction"].dropna().unique().tolist()
    )
    available_severities = [
        severity
        for severity in ["Critical", "Warning", "Informational"]
        if severity in anomaly_data["severity"].unique()
    ]

    with filter_col1:
        anomaly_channels = st.multiselect(
            "Marketing Channels",
            options=available_anomaly_channels,
            default=default_anomaly_channels,
            key="anomaly_channels",
        )

        anomaly_metrics = st.multiselect(
            "Metrics",
            options=available_anomaly_metrics,
            default=available_anomaly_metrics,
            key="anomaly_metrics",
        )

    with filter_col2:
        anomaly_severities = st.multiselect(
            "Severity",
            options=available_severities,
            default=available_severities,
            key="anomaly_severities",
        )

        anomaly_directions = st.multiselect(
            "Direction",
            options=available_anomaly_directions,
            default=available_anomaly_directions,
            key="anomaly_directions",
        )

    date_col1, date_col2 = st.columns(2)

    minimum_anomaly_date = anomaly_data["date"].min().date()
    maximum_anomaly_date = anomaly_data["date"].max().date()

    with date_col1:
        anomaly_start_date = st.date_input(
            "Start date",
            value=minimum_anomaly_date,
            min_value=minimum_anomaly_date,
            max_value=maximum_anomaly_date,
            key="anomaly_start_date",
        )

    with date_col2:
        anomaly_end_date = st.date_input(
            "End date",
            value=maximum_anomaly_date,
            min_value=minimum_anomaly_date,
            max_value=maximum_anomaly_date,
            key="anomaly_end_date",
        )

    if anomaly_start_date > anomaly_end_date:
        st.warning("Start date cannot be later than end date.")
        st.stop()

    # APPLY FILTERS

    if (
        not anomaly_channels
        or not anomaly_metrics
        or not anomaly_severities
        or not anomaly_directions
    ):
        filtered_anomalies = anomaly_data.iloc[0:0].copy()
    else:
        filtered_anomalies = filter_anomalies(
            anomaly_data,
            channels=anomaly_channels,
            metrics=anomaly_metrics,
            directions=anomaly_directions,
            severities=anomaly_severities,
            start_date=anomaly_start_date,
            end_date=anomaly_end_date,
        )

    summary = summarize_anomalies(filtered_anomalies)

    # SUMMARY KPI CARDS

    render_section_title("Anomaly Summary")

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        render_kpi_card(
            "TOTAL ANOMALIES",
            summary["total"],
            "Matching selected filters",
        )

    with k2:
        render_kpi_card(
            "CRITICAL",
            summary["critical"],
            "Three or more standard deviations",
        )

    with k3:
        render_kpi_card(
            "WARNING",
            summary["warning"],
            "Two to less than three standard deviations",
        )

    with k4:
        render_kpi_card(
            "AFFECTED CHANNELS",
            summary["affected_channels"],
            "Channels with detected anomalies",
        )

    # ANOMALY CHARTS AND RECORDS

    render_section_title("Anomaly Distribution")

    if filtered_anomalies.empty:
        st.info("No anomalies match the selected filters.")

    else:
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            severity_counts = (
                filtered_anomalies["severity"]
                .value_counts()
                .rename_axis("severity")
                .reset_index(name="count")
            )

            severity_chart = px.bar(
                severity_counts,
                x="severity",
                y="count",
                color="severity",
                title="Anomalies by Severity",
                color_discrete_map={
                    "Critical": "#DC5252",
                    "Warning": "#D97706",
                    "Informational": "#2563EB",
                },
                labels={
                    "severity": "Severity",
                    "count": "Number of Anomalies",
                },
            )

            severity_chart.update_layout(
                template="plotly_white",
                height=350,
                showlegend=False,
                paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
            )

            st.plotly_chart(
                severity_chart,
                use_container_width=True,
            )

        with chart_col2:
            channel_counts = (
                filtered_anomalies.groupby("channel")
                .size()
                .reset_index(name="count")
                .sort_values("count", ascending=True)
            )

            channel_chart = px.bar(
                channel_counts,
                x="count",
                y="channel",
                orientation="h",
                title="Anomalies by Channel",
                color="count",
                color_continuous_scale=["#BFDBFE", "#2563EB"],
                labels={
                    "count": "Number of Anomalies",
                    "channel": "Channel",
                },
            )

            channel_chart.update_layout(
                template="plotly_white",
                height=350,
                showlegend=False,
                coloraxis_showscale=False,
                paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Inter", color="#172033"),
            )

            st.plotly_chart(
                channel_chart,
                use_container_width=True,
            )

        # ANOMALY TABLE

        render_section_title("Detected Anomaly Records")

        display_columns = [
            "date",
            "channel",
            "metric",
            "actual_value",
            "rolling_mean",
            "deviation_pct",
            "direction",
            "severity",
        ]

        anomaly_table = filtered_anomalies[
            [
                column
                for column in display_columns
                if column in filtered_anomalies.columns
            ]
        ].copy()

        anomaly_table["date"] = pd.to_datetime(
            anomaly_table["date"]
        ).dt.strftime("%Y-%m-%d")

        st.dataframe(
            anomaly_table.sort_values(
                "date",
                ascending=False,
            ),
            use_container_width=True,
            hide_index=True,
        )

        csv_data = filtered_anomalies.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Anomaly Report CSV",
            data=csv_data,
            file_name="marketing_anomaly_report.csv",
            mime="text/csv",
        )

        # SELECT AND INVESTIGATE AN ANOMALY

        render_section_title("Investigate an Anomaly")

        anomaly_options = (
            filtered_anomalies
            .sort_values("date", ascending=False)
            .reset_index(drop=True)
        )

        selected_anomaly_index = st.selectbox(
            "Select anomaly",
            options=list(range(len(anomaly_options))),
            format_func=lambda index: (
                f'{anomaly_options.loc[index, "date"].date()} | '
                f'{anomaly_options.loc[index, "channel"]} | '
                f'{anomaly_options.loc[index, "metric"]} | '
                f'{anomaly_options.loc[index, "severity"]}'
            ),
            key="selected_anomaly_index",
        )

        selected_anomaly = anomaly_options.loc[
            selected_anomaly_index
        ]

        detail_col1, detail_col2 = st.columns(2)

        with detail_col1:
            st.markdown("**Observed Performance**")
            st.write(f'Channel: {selected_anomaly["channel"]}')
            st.write(f'Metric: {selected_anomaly["metric"]}')
            st.write(
                f'Actual value: '
                f'{selected_anomaly["actual_value"]:,.2f}'
            )
            st.write(
                f'Expected average: '
                f'{selected_anomaly["rolling_mean"]:,.2f}'
            )

        with detail_col2:
            st.markdown("**Detection Details**")
            st.write(f'Direction: {selected_anomaly["direction"]}')
            st.write(f'Severity: {selected_anomaly["severity"]}')
            st.write(
                f'Standard deviations from mean: '
                f'{selected_anomaly["z_score"]:.2f}'
            )

            deviation = selected_anomaly["deviation_pct"]
            if pd.notna(deviation):
                st.write(f"Deviation: {deviation:.2f}%")
            else:
                st.write("Deviation: N/A")

    st.caption(
        "Severity is a dashboard classification based on the "
        "standardized distance from the rolling mean. It is not "
        "a direct measure of financial loss."
    )


# ==========================================================
# 10. AI REPORTS PAGE
# ==========================================================

elif selected_page == "AI Reports":

    render_page_header(
        "AI Marketing Reports",
        "Explore, regenerate and download AI-powered marketing intelligence.",
    )

    report_path = Path("output") / "genai_marketing_report.md"

    report_content = st.session_state.get(
        "ai_report_content",
        data.get("ai_report", ""),
    )

    report_exists = bool(
        isinstance(report_content, str) and report_content.strip()
    )

    status_col1, status_col2 = st.columns([2, 1])

    with status_col1:
        if report_exists:
            st.success("AI marketing report is available.")
        else:
            st.warning("No generated AI report is available yet.")

    with status_col2:
        if report_path.exists():
            modified_time = pd.Timestamp(
                report_path.stat().st_mtime,
                unit="s",
            ).strftime("%d %b %Y, %I:%M %p")
            st.caption(f"Last saved: {modified_time}")
        else:
            st.caption("Report has not been saved yet.")

    action_col1, action_col2 = st.columns(2)

    with action_col1:
        regenerate_clicked = st.button(
            "Generate / Refresh AI Report",
            type="primary",
            use_container_width=True,
            help="Calls Groq to create a fresh report from the latest analytics data.",
        )

    with action_col2:
        if report_exists:
            st.download_button(
                "Download Markdown Report",
                data=report_content.encode("utf-8"),
                file_name="genai_marketing_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        else:
            st.button(
                "Download Markdown Report",
                disabled=True,
                use_container_width=True,
            )

    if regenerate_clicked:
        try:
            with st.spinner("Groq is analyzing your marketing data..."):
                generator = InsightGenerator()
                generated_result = generator.generate_report(
                    channel_ranking=data["ranking"],
                    weekly_trends=data["weekly"],
                    anomalies=data["anomalies"],
                )
                new_report = generated_result["report"]

                report_path.parent.mkdir(parents=True, exist_ok=True)
                report_path.write_text(new_report, encoding="utf-8")
                st.session_state["ai_report_content"] = new_report

            st.success("A new AI marketing report was generated and saved.")
            st.rerun()

        except Exception as error:
            st.error(f"Unable to generate the AI report: {error}")

    render_section_title("Executive Marketing Intelligence Report")

    report_content = st.session_state.get(
        "ai_report_content",
        data.get("ai_report", ""),
    )

    if isinstance(report_content, str) and report_content.strip():
        st.markdown(report_content, unsafe_allow_html=False)
    else:
        st.info(
            "No report is available. Select 'Generate / Refresh AI Report' "
            "to create one using your Groq model."
        )

    st.caption(
        "AI-generated analysis is based on the available channel ranking, "
        "weekly trend and anomaly datasets. Review recommendations before "
        "making budget or campaign decisions."
    )


# ==========================================================
# 11. FOOTER
# ==========================================================

st.markdown("---")

st.caption(
    "Marketing Intelligence Platform "
    "• Analytics powered by Python, Pandas, Plotly and Groq"
)
