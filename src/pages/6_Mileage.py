"""Mileage — trip log and IRS deduction estimate for business driving."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import ui
import core
import visits as visitlib

ui.configure("Mileage")
data = ui.load_data()
visits = data["visits"]

st.title("🚗 Mileage Tracker")
st.caption("Business miles from your visit log, with an IRS standard-mileage "
           "deduction estimate. Keep your own contemporaneous log for tax filing.")

rate = st.sidebar.number_input("IRS mileage rate ($/mile)", min_value=0.0,
                               value=core.IRS_MILEAGE_RATE, step=0.005, format="%.3f")
mil = visitlib.mileage_kpis(visits, rate)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total miles", f"{mil['total_miles']:,.0f}")
k2.metric("Miles YTD", f"{mil['ytd_miles']:,.0f}")
k3.metric("Deduction YTD", core.money(mil["deduction_ytd"]), f"@ ${rate:.3f}/mi")
k4.metric("Avg miles / trip", f"{mil['avg_miles']:.1f}")
st.divider()

# ----- Monthly miles ---------------------------------------------------------
st.subheader("Miles driven by month")
by_month = visitlib.mileage_by_month(visits, rate)
fig = px.bar(by_month, x="month", y="miles",
             labels={"month": "", "miles": "Miles"}, height=320)
fig.update_traces(marker_color="#1565C0",
                  hovertemplate="%{x|%b %Y}<br>%{y:,.0f} mi<extra></extra>")
fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns([2, 3])
with c1:
    st.subheader("Deduction by month")
    st.dataframe(
        by_month.assign(month=by_month["month"].dt.strftime("%b %Y"))
        [["month", "trips", "miles", "deduction"]],
        hide_index=True, use_container_width=True,
        column_config={
            "month": "Month", "trips": "Trips",
            "miles": st.column_config.NumberColumn("Miles", format="%.0f"),
            "deduction": st.column_config.NumberColumn("Deduction", format="$%.2f")})
    st.metric("Estimated total deduction", core.money(mil["deduction_total"]))

with c2:
    st.subheader("Trip log")
    log = visitlib.mileage_log(visits, rate)
    st.dataframe(
        log, hide_index=True, use_container_width=True, height=380,
        column_config={
            "date": st.column_config.DateColumn("Date"), "client_name": "Client",
            "service_type": "Service", "city": "City",
            "miles": st.column_config.NumberColumn("Miles", format="%.1f"),
            "deduction": st.column_config.NumberColumn("Deduction", format="$%.2f")})
    st.download_button("⬇ Download mileage log (CSV)",
                       log.to_csv(index=False), file_name="mileage_log.csv",
                       mime="text/csv")

st.divider()
st.caption("Deduction = miles × rate, an estimate only. The IRS requires a "
           "contemporaneous mileage log; confirm the current-year rate and rules "
           "with a tax professional.")
ui.sidebar_note()
