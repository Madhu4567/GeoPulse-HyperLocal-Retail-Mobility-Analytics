"""
Section 2: Footfall Analytics Page
==================================
Displays hourly footfall distribution, daily footfall trend, store-wise footfall
comparison, weekday vs. weekend analysis, and peak-hour summary table.
"""

import streamlit as st
from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.kpi_cards import render_kpi_cards
from dashboard.components.charts import (
    chart_hourly_footfall,
    chart_daily_footfall_trend,
    chart_store_footfall_comparison,
    chart_weekday_vs_weekend,
)


def render(bundle: DashboardDataBundle) -> None:
    st.subheader("Footfall Analytics")
    render_kpi_cards(bundle)

    if bundle.visits.empty:
        st.info("No confirmed store visits match the selected filters.")
        return

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_hourly_footfall(bundle.visits), width="stretch")
    with c2:
        st.plotly_chart(chart_daily_footfall_trend(bundle.visits), width="stretch")

    c3, c4 = st.columns([3, 2])
    with c3:
        if not bundle.store_footfall.empty:
            st.plotly_chart(chart_store_footfall_comparison(bundle.store_footfall, top_n=15), width="stretch")
    with c4:
        st.plotly_chart(chart_weekday_vs_weekend(bundle.visits), width="stretch")

    st.markdown("#### Store Peak-Hour & Dwell Summary")
    peak_df = (
        bundle.visits.groupby(["store_id", "store_name", "store_category", "zone_name", "hour_of_day"], as_index=False)
        .agg(hour_visits=("visit_id", "count"))
    )
    peak_idx = peak_df.groupby("store_id")["hour_visits"].idxmax()
    peak_summary = peak_df.loc[peak_idx].rename(columns={"hour_of_day": "peak_hour_utc", "hour_visits": "peak_hour_visits"})

    store_agg = (
        bundle.visits.groupby("store_id", as_index=False)
        .agg(
            total_visits=("visit_id", "count"),
            unique_visitors=("user_id", "nunique"),
            avg_dwell_minutes=("dwell_time_minutes", "mean"),
        )
    )
    store_agg["avg_dwell_minutes"] = store_agg["avg_dwell_minutes"].round(2)
    merged = store_agg.merge(peak_summary, on="store_id", how="left").sort_values("total_visits", ascending=False)
    st.dataframe(
        merged[["store_id", "store_name", "store_category", "zone_name", "total_visits", "unique_visitors", "avg_dwell_minutes", "peak_hour_utc", "peak_hour_visits"]],
        width="stretch",
        hide_index=True,
    )
