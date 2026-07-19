"""
The Notary PM — a CRM for mobile notaries
=========================================
Run with:  streamlit run src/app.py

"Salesforce without Salesforce" for a mobile-notary business: a client database,
referral tracker, visit history, revenue + mileage dashboards, a heat map of
referral sources, partnership scores, and AI-assisted follow-up emails.

This file is the home/overview page. Feature pages live in src/pages/.
"""

from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import plotly.express as px
import streamlit as st

import ui
import core
import visits as visitlib

ui.configure("Home")
data = ui.load_data()
partners, perf, clients, vis = data["partners"], data["perf"], data["clients"], data["visits"]

rev = visitlib.revenue_kpis(vis)
mil = visitlib.mileage_kpis(vis)

st.title("🖋️ The Notary PM")
st.caption("A CRM built for mobile notaries — clients, referrals, visits, revenue, "
           "mileage, and AI follow-ups. Sample data is 100% synthetic.")

# ----- Headline KPIs ---------------------------------------------------------
active_clients = int((clients["status"] == "Active").sum())
active_partners = int((perf["referrals"] > 0).sum())
due_followups = int(partners["follow_up_date"].fillna("").astype(str).str.strip().ne("").sum())

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Clients", len(clients), f"{active_clients} active")
k2.metric("Revenue YTD", core.money(rev["ytd"]), f"{core.money(rev['mtd'])} MTD")
k3.metric("Completed jobs", rev["jobs"], f"avg {core.money(rev['avg_fee'])}")
k4.metric("Miles YTD", f"{mil['ytd_miles']:,.0f}", f"{core.money(mil['deduction_ytd'])} deduction")
k5.metric("Active partners", active_partners, f"of {len(partners)} tracked")
k6.metric("Outstanding", core.money(rev["unpaid"]), "unpaid", delta_color="inverse")

st.divider()

# ----- Revenue trend + top sources ------------------------------------------
c_left, c_right = st.columns([3, 2])
with c_left:
    st.subheader("Revenue by month")
    by_month = visitlib.revenue_by_month(vis)
    if len(by_month):
        fig = px.bar(by_month, x="month", y="revenue",
                     labels={"month": "", "revenue": "Revenue ($)"}, height=320)
        fig.update_traces(marker_color="#1B5E20")
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No completed visits yet.")

with c_right:
    st.subheader("Revenue by referral source")
    by_src = visitlib.revenue_by_source(vis)
    if len(by_src):
        fig2 = px.pie(by_src, names="referral_source_group", values="revenue", hole=0.45,
                      height=320)
        fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0),
                           legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No referral revenue yet.")

st.divider()

# ----- Top partners + what to do next ---------------------------------------
c1, c2 = st.columns(2)
with c1:
    st.subheader("🏆 Top partnership scores")
    st.caption("Blends predicted fit with actual referrals delivered.")
    top = perf.sort_values("partnership_score", ascending=False).head(8)
    st.dataframe(
        top[["org_name", "source_group", "referrals", "referred_revenue", "partnership_score"]],
        hide_index=True, use_container_width=True,
        column_config={
            "org_name": "Partner", "source_group": "Type",
            "referred_revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
            "partnership_score": st.column_config.ProgressColumn(
                "Score", min_value=0, max_value=100, format="%d"),
        },
    )

with c2:
    st.subheader("📌 Next best actions")
    st.caption("High-scoring partners you haven't converted yet.")
    todo = perf[perf["outreach_status"].isin(
        ["Ready to contact", "Follow-up needed", "Contacted", "Interested"])] \
        .sort_values("partnership_score", ascending=False).head(8)
    if len(todo):
        st.dataframe(
            todo[["org_name", "outreach_status", "follow_up_date", "partnership_score"]],
            hide_index=True, use_container_width=True,
            column_config={
                "org_name": "Partner", "outreach_status": "Status",
                "follow_up_date": "Follow up", "partnership_score": "Score"},
        )
    else:
        st.success("No open follow-ups — you're all caught up.")

st.divider()
st.markdown(
    "**Explore the CRM** using the sidebar → "
    "**Clients**, **Referral Partners**, **Referral Tracker**, **Visits**, "
    "**Revenue**, **Mileage**, **Heat Map**, and **Follow-up Emails**."
)
ui.sidebar_note()
