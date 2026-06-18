"""
Notary Partnership Intelligence Dashboard — The Notary PM
=========================================================
Run with:  streamlit run src/app.py

Finds, scores, and tracks potential referral partners for a notary business.
Tabs: Map · Top Targets · Scoring & Categories · Data Quality · Outreach.
"""

from __future__ import annotations
import pathlib
import pandas as pd
import plotly.express as px
import streamlit as st

import scoring
import validation
import reports

DATA = pathlib.Path(__file__).resolve().parents[1] / "data" / "partners.csv"

TIER_COLORS = {"A — High priority": "#1B5E20", "B — Medium priority": "#F9A825", "C — Low priority": "#9E9E9E"}

st.set_page_config(page_title="Notary Partner Intelligence", layout="wide")


@st.cache_data
def load():
    return scoring.apply_scoring(pd.read_csv(DATA))


df_all = load()

# ----- Filters ---------------------------------------------------------------
st.sidebar.title("Filters")
cat = st.sidebar.multiselect("Category", sorted(df_all["category"].unique()),
                             default=sorted(df_all["category"].unique()))
city = st.sidebar.multiselect("City", sorted(df_all["city"].unique()),
                              default=sorted(df_all["city"].unique()))
status = st.sidebar.multiselect("Outreach status", sorted(df_all["outreach_status"].unique()),
                                default=sorted(df_all["outreach_status"].unique()))
min_score = st.sidebar.slider("Minimum partnership score", 0, 100, 0, 5)

df = df_all[df_all["category"].isin(cat) & df_all["city"].isin(city) &
            df_all["outreach_status"].isin(status) & (df_all["partnership_score"] >= min_score)]

# ----- Header + KPIs ---------------------------------------------------------
st.title("Notary Partnership Intelligence — The Notary PM")
st.caption("Synthetic sample data. Replace with your own PUBLIC business research before real outreach.")

issues = validation.validate(df)
isum = validation.summary(issues)
high_priority = (df["priority_tier"].str.startswith("A")).sum()
follow_due = (df["follow_up_date"].fillna("").astype(str).str.strip() != "").sum()
contactable = (df["phone"].fillna("").astype(str).str.strip() != "").sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Partners", len(df))
k2.metric("High-priority (A)", int(high_priority))
k3.metric("Avg score", f"{df['partnership_score'].mean():.0f}" if len(df) else "—")
k4.metric("Contactable", int(contactable))
k5.metric("Data issues", isum["total"], delta=f"{isum['high']} high", delta_color="inverse")
st.divider()

tab_map, tab_top, tab_score, tab_quality, tab_out = st.tabs(
    ["🗺 Map", "🎯 Top Targets", "📊 Scoring & Categories", "✅ Data Quality", "📨 Outreach"]
)

# ----- Map -------------------------------------------------------------------
with tab_map:
    st.subheader("Where your best partners are")
    st.write("Each pin is a potential partner. Color = priority tier, size = partnership score.")
    fig = px.scatter_mapbox(
        df, lat="latitude", lon="longitude",
        color="priority_tier", size="partnership_score", size_max=20,
        color_discrete_map=TIER_COLORS, hover_name="org_name",
        hover_data={"category": True, "city": True, "partnership_score": True,
                    "latitude": False, "longitude": False},
        zoom=8, height=560,
    )
    fig.update_layout(mapbox_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

# ----- Top targets -----------------------------------------------------------
with tab_top:
    st.subheader("Top referral targets")
    cols = ["org_name", "category", "city", "partnership_score", "priority_tier",
            "phone", "outreach_status"]
    st.dataframe(
        df[cols].sort_values("partnership_score", ascending=False),
        use_container_width=True, hide_index=True,
        column_config={"partnership_score": st.column_config.ProgressColumn(
            "Score", min_value=0, max_value=100, format="%d")},
    )

# ----- Scoring & categories --------------------------------------------------
with tab_score:
    st.subheader("Opportunity by category")
    cat_g = (df.groupby("category")
             .agg(partners=("org_name", "count"), avg_score=("partnership_score", "mean"))
             .sort_values("avg_score", ascending=False).reset_index())
    fig_c = px.bar(cat_g, x="avg_score", y="category", orientation="h",
                   labels={"avg_score": "Average score", "category": ""}, height=420)
    st.plotly_chart(fig_c, use_container_width=True)

    st.subheader("Score distribution")
    fig_h = px.histogram(df, x="partnership_score", nbins=20,
                         labels={"partnership_score": "Partnership score"}, height=300)
    st.plotly_chart(fig_h, use_container_width=True)
    st.caption("Scoring weights live in src/scoring.py — adjust them to match your services.")

# ----- Data quality ----------------------------------------------------------
with tab_quality:
    st.subheader("Data-quality gate")
    st.write("Fix these before outreach. Good outreach starts with clean, verified, public data.")
    if len(issues):
        st.error(f"{isum['total']} issue(s): {isum['high']} high, {isum['medium']} medium")
        st.dataframe(issues, use_container_width=True, hide_index=True)
    else:
        st.success("No data-quality issues in the current view.")

# ----- Outreach --------------------------------------------------------------
with tab_out:
    st.subheader("Outreach")
    funnel = df["outreach_status"].value_counts().reindex(
        ["Research only", "Ready to contact", "Contacted", "Follow-up needed",
         "Interested", "Partner", "Not a fit"]).fillna(0)
    st.bar_chart(funnel, horizontal=True)

    report_kind = st.radio("Report", ["Next best actions", "Category summary"], horizontal=True)
    if report_kind == "Next best actions":
        md = reports.next_best_actions(df); fname = "next_best_actions.md"
    else:
        md = reports.category_summary(df); fname = "category_summary.md"
    st.markdown(md)
    st.download_button("⬇ Download report (Markdown)", md, file_name=fname)
