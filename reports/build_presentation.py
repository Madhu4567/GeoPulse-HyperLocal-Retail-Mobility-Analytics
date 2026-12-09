"""
GeoPulse Final Presentation Builder
===================================
Generates a 12-slide executive PowerPoint deck (`reports/GeoPulse_Final_Presentation.pptx`)
using verified GeoPulse metrics across Phases 1–7.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PPTX = ROOT_DIR / "reports" / "GeoPulse_Final_Presentation.pptx"

BG_DARK = RGBColor(11, 17, 32)       # #0B1120
CARD_BG = RGBColor(30, 41, 59)       # #1E293B
ACCENT = RGBColor(56, 189, 248)      # #38BDF8
EMERALD = RGBColor(16, 185, 129)     # #10B981
TEXT_MAIN = RGBColor(248, 250, 252)  # #F8FAFC
TEXT_MUTED = RGBColor(148, 163, 184) # #94A3B8


def _style_slide_bg(slide) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK


def _add_header(slide, title_text: str, subtitle_text: str = "") -> None:
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TEXT_MAIN

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(14)
        p2.font.color.rgb = ACCENT


def _add_bullets(slide, items, top: float = 1.45, left: float = 0.7, width: float = 11.8, height: float = 5.3, font_size: int = 17) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(12)


def _add_table(slide, headers, rows, top: float = 1.6, left: float = 0.6, width: float = 12.1, height: float = 4.6) -> None:
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(14, 116, 144)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_MAIN

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_BG if r_idx % 2 == 1 else RGBColor(22, 33, 52)
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.size = Pt(13)
            p.font.color.rgb = TEXT_MAIN


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s1)
    title_box = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(2.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "GeoPulse – Hyper-Local Retail Mobility Analytics"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = TEXT_MAIN
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "Geospatial Intelligence for Smarter Retail Location Decisions"
    p2.font.size = Pt(22)
    p2.font.color.rgb = ACCENT
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(16)

    p3 = tf.add_paragraph()
    p3.text = "Phases 1–7 Delivery | Manhattan, NYC (WGS84) | December 2026"
    p3.font.size = Pt(15)
    p3.font.color.rgb = TEXT_MUTED
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(28)

    # Slide 2: Problem Statement
    s2 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s2)
    _add_header(s2, "2. Problem Statement", "Why Retail Location Strategy Requires Mobility Intelligence")
    _add_bullets(s2, [
        "Limited Visibility: Traditional POS metrics ignore where customers travel from and which commercial districts drive footfall.",
        "Raw GPS Noise: Treating every pedestrian ping near a store as a customer visit inflates demand and misleads operations.",
        "Trade Area Blind Spots: Retailers lack quantitative distance-band catchments (walkable vs. regional destination).",
        "Cannibalization Risk: Opening new stores in dense markets can dilute existing sister locations or overlap direct competitors.",
        "Privacy Requirements: Mobility insights must never expose individual user identities or movement trajectories.",
    ])

    # Slide 3: Objectives & Proposed Solution
    s3 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s3)
    _add_header(s3, "3. Objectives & Proposed Solution", "Turning Raw Telemetry into Certified Geospatial Intelligence")
    _add_bullets(s3, [
        "Quality-Gated Ingestion: Clean GPS streams and quarantine malformed or out-of-bounds pings into audit tables.",
        "Confirmed Visit Clustering: Separate ambient pings from true visits using Haversine proximity (<= 50m) and dwell (>= 5 min).",
        "Commercial Zoning & dbt Marts: Map stores and visits to Manhattan zone polygons and transform via 14 dbt SQL models.",
        "Catchment & Cannibalization Modeling: Measure travel distance bands, circular lens IoU overlap, shared patrons, and risk scores.",
        "Interactive Dashboard & Orchestration: Deliver 7-layer Kepler.gl maps + Plotly charts orchestrated by Apache Airflow.",
    ])

    # Slide 4: System Architecture
    s4 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s4)
    _add_header(s4, "4. System Architecture", "8-Layer End-to-End Analytics Platform")
    _add_table(
        s4,
        ["Layer", "Component", "Primary Responsibility", "Key Outputs"],
        [
            ["1. Sources", "Synthetic Generators", "Generate Manhattan GPS pings, stores & zones", "gps_mobility.csv, store_locations.csv"],
            ["2. Cleaning", "GPS & Store Cleaners", "Filter invalid coords, accuracy >100m, duplicates", "cleaned_gps_mobility.csv (22,991)"],
            ["3. Spatial", "Haversine & Sedona", "Nearest-store mapping, dwell visits, spatial joins", "detected_store_visits.csv (3,487)"],
            ["4. Zoning", "Commercial Zoning", "Geodesic zone areas & point-in-polygon joins", "store_zone_mapping, visit_zone_mapping"],
            ["5–6. Warehouse & dbt", "Snowflake + dbt", "Medallion SQL models (5 Stg, 4 Int, 5 Marts)", "5 certified footfall & zone marts"],
            ["7. Analytics", "Catchment & Risk", "Buffers, lens IoU overlap, Jaccard & risk score", "catchment_overlap, risk_scores (325)"],
            ["8. Viz & Orchestration", "Kepler.gl + Airflow", "7-layer dashboard + 11-task geopulse_pipeline DAG", "Streamlit UI + execution report"],
        ],
    )

    # Slide 5: Technology Stack
    s5 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s5)
    _add_header(s5, "5. Technology Stack", "Modular Open-Source & Cloud Warehouse Stack")
    _add_table(
        s5,
        ["Domain", "Technology", "Purpose in GeoPulse"],
        [
            ["Core Processing", "Python 3.12, Pandas 3.1, NumPy 2.5", "Data generation, cleaning, vectorized math, analytics pipelines"],
            ["Geospatial", "Haversine, Sedona, Shapely 2.2, GeoPandas 1.2", "Great-circle distances, polygon intersections, WGS84 geodesic rings"],
            ["Warehousing & SQL", "Snowflake, dbt (14 SQL models + 4 tests)", "Medallion database schemas & automated analytical marts"],
            ["Orchestration", "Apache Airflow 2.x + Local Runner", "11-task DAG dependencies, retries, validation gates"],
            ["Visualization", "Kepler.gl 0.4.0, Plotly 7.2, Streamlit 1.68", "Interactive 7-layer WebGL maps, 11 charts, 7 global filters"],
        ],
    )

    # Slide 6: Data Engineering & Spatial Processing
    s6 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s6)
    _add_header(s6, "6. Data Engineering & Spatial Processing", "Verified Phase 2 Pipeline Outputs")
    _add_bullets(s6, [
        "Raw GPS Ingestion: 25,152 observations generated across 500 anonymized users (Nov 1–7, 2026) with 501 injected anomalies.",
        "Data Quality Cleaning: 22,991 valid records retained; 2,161 malformed/out-of-bounds records quarantined (8.59% rejection rate).",
        "Nearest-Store Mapping: 22,988 of 22,991 valid pings fall within 5.0 km threshold (mean nearest distance: 0.135 km).",
        "Visit Dwell Detection: 17,750 radius pings clustered into 3,487 verified store visits (mean dwell: 22.83 min, median: 21.68 min).",
        "Sedona Spatial Engine: Verified 17,872 proximity pairs (<= 50m) with 100% Haversine consistency.",
    ])

    # Slide 7: Footfall & Commercial Zoning Analytics
    s7 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s7)
    _add_header(s7, "7. Footfall & Commercial Zoning Analytics", "Verified Phase 3 dbt Marts & Zone Performance")
    _add_table(
        s7,
        ["Zone ID", "Commercial Zone Name", "Area (km²)", "Stores", "Total Visits", "Unique Patrons", "Density (Visits/km²)"],
        [
            ["ZN_001", "Midtown / Herald Square Retail Core", "0.98", "5", "684", "366", "698.81"],
            ["ZN_003", "Union Square / Flatiron Hub", "1.03", "6", "674", "379", "654.05"],
            ["ZN_005", "Upper East Side Luxury Corridor", "1.34", "5", "544", "332", "406.27"],
            ["ZN_002", "SoHo Historic Commercial Corridor", "1.03", "3", "285", "219", "276.48"],
            ["ZN_004", "Financial District Commerce Center", "1.01", "1", "134", "117", "132.38"],
            ["ZN_006", "Chelsea / Meatpacking Highline District", "1.12", "0", "0", "0", "0.00 (Whitespace)"],
        ],
    )

    # Slide 8: Catchment & Cannibalization Analysis
    s8 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s8)
    _add_header(s8, "8. Catchment & Cannibalization Analysis", "Separating Geographic Overlap from Direct Cannibalization")
    _add_bullets(s8, [
        "Store Catchment Profiles (26 Active Stores): 14 Hyper-Local Walkable (53.8%), 4 District-Level (15.4%), 8 Regional Destination (30.8%).",
        "Geodesic Buffer Geometry: Generated 78 closed 36-vertex WGS84 polygon rings across 1 km, 3 km, and 5 km thresholds.",
        "Overlap vs. Cannibalization: 159 of 325 store pairs share >50% buffer overlap, yet only 3 pairs (0.9%) exhibit High Risk (>= 60.0).",
        "Top Risk #1: Roast & Bean Midtown (STR_021 vs STR_028) — Score 71.02 (Internal Brand Cannibalization, 287m apart).",
        "Top Risk #2 & #3: Barneys Corner UES (61.63, 286m) & 7-Express vs QuickStop Union Sq (61.02, 181m).",
        "Vulnerability Distribution: 6 High, 16 Moderate, and 4 Low Vulnerability stores.",
    ])

    # Slide 9: Dashboard Demonstration
    s9 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s9)
    _add_header(s9, "9. Kepler.gl Interactive Dashboard", "5 Analytical Views, 7 WebGL Map Layers & 7 Global Filters")
    _add_bullets(s9, [
        "Executive Overview: 6 live KPI cards (26 Stores, 3,487 Visits, 500 Visitors, 6 Zones, 22.83m Dwell, 3 High-Risk Pairs).",
        "Footfall Analytics: Diurnal hourly curve, 7-day trend (Nov 1–7), normalized Weekday vs. Weekend chart & peak hours.",
        "7 Kepler.gl Layers: Retail Stores, Privacy-Safe GPS Heatmap (no user_id), 3D Hexagons (adjustable radius), Zones, Catchments, Shapely Overlap Lenses, and Cannibalization Arcs.",
        "Interactive Cross-Filtering: Date Range, Region, Commercial Zone, Store Category, Store, Catchment Profile/Rings, Risk Tier.",
        "Analytical Guardrails: Explicit notices separating raw GPS pings from visits and mobility risk from proven sales loss.",
    ])

    # Slide 10: Airflow Pipeline & Integration
    s10 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s10)
    _add_header(s10, "10. Apache Airflow Integration", "11-Stage Automated Workflow (`geopulse_pipeline`)")
    _add_bullets(s10, [
        "Production DAG: `airflow/dags/geopulse_pipeline.py` schedules daily runs at 02:00 UTC with retries=2 & failure callbacks.",
        "Strict Sequential Dependencies: Input Validation -> Cleaning -> Spatial/Sedona -> Zoning -> dbt -> Footfall -> Catchment -> Overlap -> Cannibalization -> Output Integrity Gate -> Dashboard Prep.",
        "Fail-Fast Validation Gates: Pipeline halts immediately on missing files, empty tables, schema drift, or visit count mismatch.",
        "Cross-Platform Execution: Docker Compose (`airflow/docker-compose.yml`) for Linux/WSL2 + native Windows runner (`run_local_pipeline.py`).",
        "Automated Audit Trail: Outputs structured timing & validation metrics to `data/quality/pipeline_execution_report.json`.",
    ])

    # Slide 11: Testing Results & Challenges
    s11 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s11)
    _add_header(s11, "11. Testing Results & Engineering Challenges", "Comprehensive Verification Across All Modules")
    _add_bullets(s11, [
        "Automated Test Suite: 100% pass rate across Unit, Integration, Zoning, dbt, Catchment, Cannibalization, Dashboard, and Airflow tests.",
        "Challenge 1 (Degree Distortion): Solved by WGS84 spherical trigonometry buffers and geodesic spherical-excess area integration.",
        "Challenge 2 (SQLite Date Coercion): Fixed `CAST(x AS DATE)` truncation in `dbt_geopulse/local_runner.py` to preserve Nov 1–7 dates.",
        "Challenge 3 (Kepler.gl 0.4.0 API): Migrated from deprecated `_repr_html_()` to `export_map_html` with free MapLibre `dark-matter` basemaps.",
        "Challenge 4 (Privacy Protection): Stripped `user_id` at ingestion and binned GPS points to ~11m grid cells for map heatmaps.",
    ])

    # Slide 12: Conclusion & Future Scope
    s12 = prs.slides.add_slide(blank_layout)
    _style_slide_bg(s12)
    _add_header(s12, "12. Conclusion & Future Scope", "Platform Readiness & Strategic Roadmap")
    _add_bullets(s12, [
        "Project Conclusion: GeoPulse delivers an end-to-end, privacy-safe geospatial analytics platform ready for retail demonstration.",
        "Limitation Acknowledgment: Synthetic 7-day Manhattan dataset; live Snowflake warehouse sync awaits account credentials.",
        "Future 1 (POS Revenue Integration): Calibrate cannibalization risk weights against real store-level transaction elasticity.",
        "Future 2 (Expansion Site Scoring): Score underserved zones such as `ZN_006` Chelsea / Meatpacking (currently 0 stores).",
        "Future 3 (Real-Time Streaming): Extend batch Airflow orchestration to Kafka + Spark Structured Streaming ingestion.",
    ])

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    saved = build_presentation()
    print(f"[PresentationBuilder] Saved 12-slide presentation to: {saved}")
