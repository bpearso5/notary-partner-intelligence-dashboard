"""Referral Partners — score, map, and vet potential referral sources.

Covers the five referral segments a mobile notary lives on: hospitals,
attorneys, nursing homes, realtors, and loan officers / title companies.
"""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import ui
import core
import validation
import reports

ui.configure("Referral Partners")
data = ui.load_data()
perf = data["perf"]

st.title("🤝 Referral Partners")
st.caption("Find, score, and vet the organizations that send you work. "
           "Partnership score blends predicted fit with referrals actually delivered.")

# ----- Filters ---------------------------------------------------------------
f1, f2, f3 = st.columns(3)
groups = f1.multiselect("Referral segment", core.SOURCE_GROUP_ORDER,
                        default=core.SOURCE_GROUP_ORDER)
cities = f2.multiselect("City", sorted(perf["city"].unique()),
                        default=sorted(perf["city"].unique()))
min_score = f3.slider("Minimum partnership score", 0, 100, 0, 5)

df = perf[perf["source_group"].isin(groups) & perf["city"].isin(cities)
          & (perf["partnership_score"] >= min_score)]

issues = validation.validate(df)
isum = validation.summary(issues)
high = int(df["priority_tier"].str.startswith("A").sum())
k1, k2, k3, k4 = st.columns(4)
k1.metric("Partners", len(df))
k2.metric("High-priority (A)", high)
k3.metric("Avg score", f"{df['partnership_score'].mean():.0f}" if len(df) else "—")
k4.metric("Data issues", isum["total"], delta=f"{isum['high']} high", delta_color="inverse")
st.divider()

tab_map, tab_top, tab_cat, tab_quality, tab_out = st.tabs(
    ["🗺 Map", "🎯 Top targets", "📊 By segment", "✅ Data quality", "📨 Outreach"])

# ----- Map -------------------------------------------------------------------
with tab_map:
    st.subheader("Where your best partners are")
    st.write("Each pin is a potential partner. Color = priority tier, size = score.")
    fig = px.scatter_mapbox(
        df, lat="latitude", lon="longitude",
        color="priority_tier", size="partnership_score", size_max=20,
        color_discrete_map=core.TIER_COLORS, hover_name="org_name",
        hover_data={"source_group": True, "city": True, "partnership_score": True,
                    "referrals": True, "latitude": False, "longitude": False},
        zoom=8, height=560)
    fig.update_layout(mapbox_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

# ----- Top targets -----------------------------------------------------------
with tab_top:
    st.subheader("Top referral targets")
    cols = ["org_name", "source_group", "city", "partnership_score", "fit_score",
            "referrals", "referred_revenue", "phone", "outreach_status"]
    st.dataframe(
        df[cols].sort_values("partnership_score", ascending=False),
        use_container_width=True, hide_index=True,
        column_config={
            "org_name": "Partner", "source_group": "Segment",
            "partnership_score": st.column_config.ProgressColumn(
                "Score", min_value=0, max_value=100, format="%d"),
            "fit_score": st.column_config.NumberColumn("Fit", format="%d"),
            "referred_revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
            "outreach_status": "Status"},
    )

# ----- By segment ------------------------------------------------------------
with tab_cat:
    st.subheader("Opportunity by referral segment")
    g = (df.groupby("source_group")
         .agg(partners=("org_name", "count"), avg_score=("partnership_score", "mean"))
         .reindex(core.SOURCE_GROUP_ORDER).dropna().reset_index())
    fig_c = px.bar(g, x="avg_score", y="source_group", orientation="h",
                   labels={"avg_score": "Average score", "source_group": ""}, height=380)
    fig_c.update_traces(marker_color="#1B5E20")
    st.plotly_chart(fig_c, use_container_width=True)

    st.subheader("Score distribution")
    fig_h = px.histogram(df, x="partnership_score", nbins=20,
                         labels={"partnership_score": "Partnership score"}, height=280)
    st.plotly_chart(fig_h, use_container_width=True)
    st.caption("Scoring weights live in src/scoring.py; performance blend in src/referrals.py.")

# ----- Data quality ----------------------------------------------------------
with tab_quality:
    st.subheader("Data-quality gate")
    st.write("Fix these before outreach. Good outreach starts with clean, verified, "
             "public data.")
    if len(issues):
        st.error(f"{isum['total']} issue(s): {isum['high']} high, {isum['medium']} medium")
        st.dataframe(issues, use_container_width=True, hide_index=True)
    else:
        st.success("No data-quality issues in the current view.")

# ----- Outreach --------------------------------------------------------------
with tab_out:
    st.subheader("Outreach funnel")
    funnel = df["outreach_status"].value_counts().reindex(core.OUTREACH_FUNNEL).fillna(0)
    st.bar_chart(funnel, horizontal=True)

    kind = st.radio("Report", ["Next best actions", "Category summary"], horizontal=True)
    md = reports.next_best_actions(df) if kind == "Next best actions" \
        else reports.category_summary(df)
    fname = "next_best_actions.md" if kind == "Next best actions" else "category_summary.md"
    st.markdown(md)
    st.download_button("⬇ Download report (Markdown)", md, file_name=fname)

ui.sidebar_note()
