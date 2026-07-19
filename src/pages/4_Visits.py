"""Visits — the full appointment / signing log, filterable, with quick add."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import datetime as dt
import streamlit as st

import ui
import core

ui.configure("Visits")
data = ui.load_data()
visits, clients = data["visits"], data["clients"]

st.title("🗓️ Visit History")
st.caption("Every appointment and signing — service, fee, miles, and referral source.")

done = core.completed_visits(visits)
scheduled = visits[visits["visit_status"] == "Scheduled"]
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total visits", len(visits))
k2.metric("Completed", len(done))
k3.metric("Upcoming", len(scheduled))
k4.metric("Avg signatures", f"{done['signatures'].mean():.1f}" if len(done) else "—")
st.divider()

tab_log, tab_upcoming, tab_add = st.tabs(["📋 Log", "⏭ Upcoming", "➕ Add visit"])

# ----- Log -------------------------------------------------------------------
with tab_log:
    f1, f2, f3 = st.columns(3)
    svc = f1.multiselect("Service", sorted(visits["service_type"].unique()),
                         default=sorted(visits["service_type"].unique()))
    stat = f2.multiselect("Status", sorted(visits["visit_status"].unique()),
                          default=sorted(visits["visit_status"].unique()))
    q = f3.text_input("Search client")

    view = visits[visits["service_type"].isin(svc) & visits["visit_status"].isin(stat)]
    if q:
        view = view[view["client_name"].str.contains(q, case=False, na=False)]
    view = view.sort_values("date", ascending=False)

    st.dataframe(
        view[["date", "client_name", "service_type", "location_type", "city",
              "fee", "miles", "referral_partner_name", "payment_status", "visit_status"]],
        hide_index=True, use_container_width=True,
        column_config={
            "date": st.column_config.DateColumn("Date"), "client_name": "Client",
            "service_type": "Service", "location_type": "Location",
            "fee": st.column_config.NumberColumn("Fee", format="$%d"),
            "miles": st.column_config.NumberColumn("Miles", format="%.1f"),
            "referral_partner_name": "Referred by",
            "payment_status": "Payment", "visit_status": "Status"},
    )
    st.caption(f"{len(view)} of {len(visits)} visits shown.")

# ----- Upcoming --------------------------------------------------------------
with tab_upcoming:
    st.subheader("Scheduled appointments")
    up = scheduled.sort_values("date")
    if len(up):
        st.dataframe(
            up[["date", "client_name", "service_type", "location_type", "city", "fee"]],
            hide_index=True, use_container_width=True,
            column_config={"date": st.column_config.DateColumn("Date"),
                           "fee": st.column_config.NumberColumn("Fee", format="$%d")})
    else:
        st.info("No upcoming appointments scheduled.")

# ----- Add visit -------------------------------------------------------------
with tab_add:
    st.subheader("Log a new visit")
    with st.form("add_visit", clear_on_submit=True):
        names = clients.sort_values("client_name")["client_name"].tolist()
        a1, a2 = st.columns(2)
        client_name = a1.selectbox("Client", names)
        date = a2.date_input("Date", dt.date.today())
        service = a1.selectbox("Service", core.SERVICE_TYPES)
        location = a2.selectbox("Location", ["Client home", "Office", "Hospital",
                                             "Care facility", "Title office", "Remote online"])
        fee = a1.number_input("Fee ($)", min_value=0, value=100, step=5)
        miles = a2.number_input("Miles driven", min_value=0.0, value=12.0, step=1.0)
        signatures = a1.number_input("Signatures", min_value=1, value=3, step=1)
        payment = a2.selectbox("Payment", ["Paid", "Unpaid"])
        status = a1.selectbox("Status", ["Completed", "Scheduled", "Cancelled"])
        submitted = st.form_submit_button("Log visit")
        if submitted:
            crow = clients[clients["client_name"] == client_name].iloc[0]
            raw = core.load_visits()
            vid = core.next_id(raw, "visit_id", "V", 4)
            pid = crow.get("referred_by_partner_id", "") or ""
            core.append_visit({
                "visit_id": vid, "date": date.isoformat(),
                "client_id": crow["client_id"], "client_name": client_name,
                "service_type": service, "location_type": location,
                "city": crow["city"], "county": crow.get("county", ""),
                "signatures": int(signatures), "after_hours": False,
                "fee": int(fee), "miles": float(miles), "duration_min": 45,
                "referral_partner_id": pid,
                "referral_source_group": "" if pid else "Direct",
                "visit_status": status, "payment_status": payment,
                "latitude": crow["latitude"], "longitude": crow["longitude"], "notes": "",
            })
            ui.refresh()
            st.success(f"Logged visit {vid} for {client_name}.")

ui.sidebar_note()
