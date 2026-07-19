"""Revenue — earnings dashboard by month, service, and referral source."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import ui
import core
import visits as visitlib

ui.configure("Revenue")
data = ui.load_data()
visits = data["visits"]

st.title("💵 Revenue Dashboard")
st.caption("Earned income from completed visits — trends, service mix, and what's "
           "still outstanding.")

rev = visitlib.revenue_kpis(visits)
paid_rate = (1 - rev["unpaid"] / rev["total_revenue"]) * 100 if rev["total_revenue"] else 0
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total revenue", core.money(rev["total_revenue"]))
k2.metric("Year to date", core.money(rev["ytd"]))
k3.metric("This month", core.money(rev["mtd"]))
k4.metric("Avg per job", core.money(rev["avg_fee"]))
k5.metric("Outstanding", core.money(rev["unpaid"]), f"{paid_rate:.0f}% collected",
          delta_color="inverse")
st.divider()

# ----- Monthly trend ---------------------------------------------------------
st.subheader("Monthly revenue")
by_month = visitlib.revenue_by_month(visits)
fig = px.bar(by_month, x="month", y="revenue",
             labels={"month": "", "revenue": "Revenue ($)"}, height=340)
fig.update_traces(marker_color="#1B5E20",
                  hovertemplate="%{x|%b %Y}<br>$%{y:,.0f}<extra></extra>")
fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns(2)
# ----- By service ------------------------------------------------------------
with c1:
    st.subheader("Revenue by service type")
    by_svc = visitlib.revenue_by_service(visits)
    fig2 = px.bar(by_svc.sort_values("revenue"), x="revenue", y="service_type",
                  orientation="h", labels={"revenue": "Revenue ($)", "service_type": ""},
                  height=380)
    fig2.update_traces(marker_color="#2E7D32")
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(
        by_svc, hide_index=True, use_container_width=True,
        column_config={
            "service_type": "Service", "jobs": "Jobs",
            "revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
            "avg_fee": st.column_config.NumberColumn("Avg fee", format="$%d")})

# ----- By source -------------------------------------------------------------
with c2:
    st.subheader("Revenue by referral source")
    by_src = visitlib.revenue_by_source(visits)
    fig3 = px.pie(by_src, names="referral_source_group", values="revenue", hole=0.45,
                  height=380)
    fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0),
                       legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig3, use_container_width=True)

st.divider()
st.caption("Revenue counts **completed** visits only; scheduled and cancelled jobs "
           "are excluded from earned totals.")
ui.sidebar_note()
