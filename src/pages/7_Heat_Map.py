"""Heat Map — geographic density of referral sources and completed visits."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import ui
import core

ui.configure("Heat Map")
data = ui.load_data()
perf, visits = data["perf"], data["visits"]

st.title("🔥 Referral Heat Map")
st.caption("See where your referral sources and your actual work cluster — so you "
           "know which neighborhoods to cultivate.")

layer = st.radio(
    "Show", ["Referral partners (by score)", "Referral partners (by referrals sent)",
             "Completed visits (by revenue)"], horizontal=True)

seg = st.multiselect("Referral segment", core.SOURCE_GROUP_ORDER,
                     default=core.SOURCE_GROUP_ORDER)

if layer.startswith("Referral partners"):
    df = perf[perf["source_group"].isin(seg)].copy()
    z = "partnership_score" if "score" in layer else "referrals"
    if z == "referrals":
        df = df[df["referrals"] > 0]
    label = "partnership score" if z == "partnership_score" else "referrals sent"
    title = f"Partner density weighted by {label}"
else:
    done = core.completed_visits(visits)
    df = done[done["referral_source_group"].isin(seg + ["Direct"])].copy()
    z = "fee"
    title = "Visit density weighted by revenue"

st.subheader(title)
if len(df):
    fig = px.density_mapbox(
        df, lat="latitude", lon="longitude", z=z, radius=28,
        center=dict(lat=36.05, lon=-86.7), zoom=8, height=600,
        color_continuous_scale="YlOrRd")
    fig.update_layout(mapbox_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No records match the current filter.")

# ----- City rollup -----------------------------------------------------------
st.divider()
st.subheader("By city")
if layer.startswith("Referral partners"):
    roll = (perf[perf["source_group"].isin(seg)]
            .groupby("city")
            .agg(partners=("org_name", "count"), referrals=("referrals", "sum"),
                 revenue=("referred_revenue", "sum"))
            .sort_values("revenue", ascending=False).reset_index())
    st.dataframe(roll, hide_index=True, use_container_width=True,
                 column_config={"city": "City", "partners": "Partners",
                                "referrals": "Referrals",
                                "revenue": st.column_config.NumberColumn("Revenue", format="$%d")})
else:
    done = core.completed_visits(visits)
    roll = (done.groupby("city")
            .agg(visits=("visit_id", "count"), revenue=("fee", "sum"))
            .sort_values("revenue", ascending=False).reset_index())
    st.dataframe(roll, hide_index=True, use_container_width=True,
                 column_config={"city": "City", "visits": "Visits",
                                "revenue": st.column_config.NumberColumn("Revenue", format="$%d")})

ui.sidebar_note()
