"""
GeoPulse Analytical Plotly Charts
=================================
Reusable, theme-consistent Plotly visualizations for Executive Overview,
Footfall Analytics, Catchment Analysis, and Cannibalization Risk.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


GEOPULSE_PALETTE = [
    "#0EA5E9",  # Sky blue
    "#10B981",  # Emerald
    "#F59E0B",  # Amber
    "#EF4444",  # Red
    "#8B5CF6",  # Violet
    "#EC4899",  # Pink
    "#14B8A6",  # Teal
]

RISK_COLOR_MAP = {
    "High Risk": "#EF4444",
    "Medium Risk": "#F59E0B",
    "Low Risk": "#10B981",
}

TEMPLATE = "plotly_dark"


def _apply_layout(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#F8FAFC")),
        template=TEMPLATE,
        height=height,
        margin=dict(l=20, r=20, t=48, b=20),
        paper_bgcolor="rgba(15, 23, 42, 0.65)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def chart_store_footfall_comparison(store_footfall: pd.DataFrame, top_n: int = 15) -> go.Figure:
    """Horizontal bar chart comparing store visits & unique visitors."""
    df = store_footfall.sort_values("total_visits", ascending=False).head(top_n).sort_values("total_visits")
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=df["store_name"],
            x=df["total_visits"],
            name="Total Visits",
            orientation="h",
            marker_color="#0EA5E9",
            hovertemplate="%{y}<br>Total Visits: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=df["store_name"],
            x=df["unique_visitors"],
            name="Unique Visitors",
            orientation="h",
            marker_color="#10B981",
            hovertemplate="%{y}<br>Unique Visitors: %{x:,}<extra></extra>",
        )
    )
    fig.update_layout(barmode="group", xaxis_title="Count", yaxis_title="")
    return _apply_layout(fig, f"Top {len(df)} Stores: Total Visits vs. Unique Visitors", height=420)


def chart_zone_footfall_comparison(zone_footfall: pd.DataFrame) -> go.Figure:
    """Bar chart comparing commercial zones by total visits and visit density."""
    df = zone_footfall.sort_values("total_zone_visits", ascending=False)
    fig = px.bar(
        df,
        x="zone_name",
        y="total_zone_visits",
        color="zone_type",
        text="total_zone_visits",
        color_discrete_sequence=GEOPULSE_PALETTE,
        labels={"zone_name": "Commercial Zone", "total_zone_visits": "Total Visits", "zone_type": "Zone Type"},
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=-20)
    return _apply_layout(fig, "Commercial Zone Footfall Comparison", height=400)


def chart_hourly_footfall(visits_df: pd.DataFrame) -> go.Figure:
    """Line + area chart showing diurnal hourly footfall pattern and peak hour."""
    hourly = (
        visits_df.groupby("hour_of_day", as_index=False)
        .agg(visits=("visit_id", "count"), unique_visitors=("user_id", "nunique"))
        .sort_values("hour_of_day")
    )
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=hourly["hour_of_day"],
            y=hourly["visits"],
            mode="lines+markers",
            name="Confirmed Visits",
            line=dict(color="#0EA5E9", width=3),
            fill="tozeroy",
            fillcolor="rgba(14, 165, 233, 0.15)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=hourly["hour_of_day"],
            y=hourly["unique_visitors"],
            mode="lines+markers",
            name="Unique Visitors",
            line=dict(color="#10B981", width=2, dash="dot"),
        )
    )
    if not hourly.empty:
        peak_row = hourly.loc[hourly["visits"].idxmax()]
        fig.add_annotation(
            x=int(peak_row["hour_of_day"]),
            y=int(peak_row["visits"]),
            text=f"Peak: {int(peak_row['hour_of_day']):02d}:00 ({int(peak_row['visits'])} visits)",
            showarrow=True,
            arrowhead=2,
            font=dict(color="#FDE047"),
        )
    fig.update_xaxes(dtick=1, title="Hour of Day (UTC)")
    fig.update_yaxes(title="Volume")
    return _apply_layout(fig, "Hourly Footfall Distribution & Peak Hour", height=380)


def chart_daily_footfall_trend(visits_df: pd.DataFrame) -> go.Figure:
    """Daily footfall trend across exact calendar dates."""
    daily = (
        visits_df.groupby(["visit_date", "day_of_week"], as_index=False)
        .agg(visits=("visit_id", "count"), unique_visitors=("user_id", "nunique"))
        .sort_values("visit_date")
    )
    daily["date_label"] = daily["visit_date"] + " (" + daily["day_of_week"].str[:3] + ")"
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=daily["date_label"],
            y=daily["visits"],
            name="Daily Visits",
            marker_color="#38BDF8",
            text=daily["visits"],
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily["date_label"],
            y=daily["unique_visitors"],
            name="Daily Unique Visitors",
            mode="lines+markers",
            line=dict(color="#F59E0B", width=3),
        )
    )
    fig.update_yaxes(title="Visit Count")
    return _apply_layout(fig, "Daily Footfall Trend", height=380)


def chart_weekday_vs_weekend(visits_df: pd.DataFrame) -> go.Figure:
    """Normalized comparison of Weekday vs. Weekend daily average footfall."""
    df = visits_df.copy()
    df["period_type"] = df["is_weekend"].map({True: "Weekend (Sat-Sun)", False: "Weekday (Mon-Fri)"})
    summary = (
        df.groupby("period_type", as_index=False)
        .agg(
            total_visits=("visit_id", "count"),
            active_days=("visit_date", "nunique"),
            avg_dwell=("dwell_time_minutes", "mean"),
        )
    )
    summary["avg_daily_visits"] = (summary["total_visits"] / summary["active_days"].clip(lower=1)).round(1)
    fig = px.bar(
        summary,
        x="period_type",
        y="avg_daily_visits",
        color="period_type",
        text="avg_daily_visits",
        color_discrete_map={"Weekday (Mon-Fri)": "#0EA5E9", "Weekend (Sat-Sun)": "#8B5CF6"},
        labels={"period_type": "Day Type", "avg_daily_visits": "Avg Visits / Day"},
    )
    fig.update_traces(textposition="outside")
    return _apply_layout(fig, "Weekday vs. Weekend (Avg Daily Visits)", height=360)


def chart_distance_band_distribution(distance_catchment: pd.DataFrame) -> go.Figure:
    """Stacked / grouped distribution of visitors across catchment distance bands."""
    band_order = [
        "Primary Catchment (0-1 km)",
        "Secondary Catchment (1-3 km)",
        "Tertiary Catchment (3-5 km)",
        "Extended Catchment (> 5 km)",
    ]
    agg = (
        distance_catchment.groupby("distance_band", as_index=False)
        .agg(total_visits=("total_visits", "sum"), avg_visitor_pct=("visitor_percentage", "mean"))
    )
    agg["distance_band"] = pd.Categorical(agg["distance_band"], categories=band_order, ordered=True)
    agg = agg.sort_values("distance_band")
    fig = px.bar(
        agg,
        x="distance_band",
        y="total_visits",
        color="distance_band",
        text="total_visits",
        color_discrete_sequence=["#10B981", "#0EA5E9", "#F59E0B", "#8B5CF6"],
        labels={"distance_band": "Distance Band", "total_visits": "Total Visits"},
    )
    fig.update_traces(textposition="outside")
    return _apply_layout(fig, "Catchment Visits by Travel Distance Band", height=380)


def chart_catchment_profile_comparison(catchment_summary: pd.DataFrame) -> go.Figure:
    """Stacked horizontal bar of store catchment band percentages."""
    df = catchment_summary.sort_values("primary_catchment_pct", ascending=True).tail(15)
    fig = go.Figure()
    bands = [
        ("primary_catchment_pct", "Primary (0-1 km)", "#10B981"),
        ("secondary_catchment_pct", "Secondary (1-3 km)", "#0EA5E9"),
        ("tertiary_catchment_pct", "Tertiary (3-5 km)", "#F59E0B"),
        ("extended_catchment_pct", "Extended (>5 km)", "#8B5CF6"),
    ]
    for col, label, color in bands:
        fig.add_trace(
            go.Bar(
                y=df["store_name"],
                x=df[col],
                name=label,
                orientation="h",
                marker_color=color,
            )
        )
    fig.update_layout(barmode="stack", xaxis_title="Visitor Share (%)", yaxis_title="")
    return _apply_layout(fig, "Store Catchment Composition (% by Distance Band)", height=440)


def chart_visitor_origin_zones(visitor_origin: pd.DataFrame) -> go.Figure:
    """Distribution of store visitors across origin commercial zones."""
    agg = (
        visitor_origin.groupby("origin_zone_name", as_index=False)
        .agg(total_visits=("total_visits", "sum"), avg_distance_km=("average_distance_km", "mean"))
        .sort_values("total_visits", ascending=False)
    )
    fig = px.bar(
        agg,
        x="origin_zone_name",
        y="total_visits",
        color="avg_distance_km",
        text="total_visits",
        color_continuous_scale="Viridis",
        labels={"origin_zone_name": "Visitor Origin Zone", "total_visits": "Visits Originating", "avg_distance_km": "Avg Travel (km)"},
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=-20)
    return _apply_layout(fig, "Visitor Origin Zone Distribution", height=390)


def chart_cannibalization_risk_distribution(risk_df: pd.DataFrame) -> go.Figure:
    """Donut / bar breakdown of store pairs by cannibalization risk tier."""
    counts = risk_df["risk_tier"].value_counts().reset_index()
    counts.columns = ["risk_tier", "pair_count"]
    fig = px.pie(
        counts,
        names="risk_tier",
        values="pair_count",
        hole=0.52,
        color="risk_tier",
        color_discrete_map=RISK_COLOR_MAP,
    )
    fig.update_traces(textinfo="label+value+percent")
    return _apply_layout(fig, "Store Pairs by Cannibalization Risk Tier", height=360)


def chart_top_cannibalization_pairs(risk_df: pd.DataFrame, top_n: int = 12) -> go.Figure:
    """Stacked factor contribution chart for highest-risk store pairs."""
    df = risk_df.sort_values("cannibalization_risk_score", ascending=False).head(top_n).copy()
    df["pair_label"] = df["store_a_id"] + " vs " + df["store_b_id"]
    df = df.iloc[::-1]

    fig = go.Figure()
    components = [
        ("overlap_score", 0.30, "Catchment Overlap (30%)", "#0EA5E9"),
        ("shared_visitor_score", 0.30, "Shared Visitors (30%)", "#8B5CF6"),
        ("proximity_score", 0.15, "Proximity (15%)", "#F59E0B"),
        ("jaccard_score", 0.15, "Jaccard (15%)", "#10B981"),
        ("zone_score", 0.10, "Same Zone (10%)", "#EC4899"),
    ]
    for col, weight, label, color in components:
        fig.add_trace(
            go.Bar(
                y=df["pair_label"],
                x=(df[col] * weight).round(2),
                name=label,
                orientation="h",
                marker_color=color,
            )
        )
    fig.update_layout(barmode="stack", xaxis_title="Weighted Base Score Contribution", yaxis_title="")
    return _apply_layout(fig, f"Top {len(df)} Store Pairs: Risk Factor Decomposition", height=420)


def chart_overlap_vs_shared_visitors(risk_df: pd.DataFrame) -> go.Figure:
    """Scatter plot contrasting geographic catchment overlap vs. actual shared visitor %."""
    df = risk_df.copy()
    df["pair_name"] = df["store_a_name"] + " ↔ " + df["store_b_name"]
    fig = px.scatter(
        df,
        x="overlap_score",
        y="avg_shared_visitor_pct",
        size="cannibalization_risk_score",
        color="risk_tier",
        hover_name="pair_name",
        hover_data={
            "distance_km": True,
            "shared_visitors": True,
            "jaccard_similarity": True,
            "cannibalization_risk_score": True,
            "is_same_category": True,
        },
        color_discrete_map=RISK_COLOR_MAP,
        labels={
            "overlap_score": "Geographic Catchment Overlap (%)",
            "avg_shared_visitor_pct": "Avg Shared Visitor Rate (%)",
            "risk_tier": "Risk Tier",
        },
    )
    return _apply_layout(fig, "Geographic Overlap vs. Shared Patron Rate", height=400)
