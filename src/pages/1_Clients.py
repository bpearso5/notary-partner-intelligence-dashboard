"""Clients — the notary's client database with visit history + referral source."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import datetime as dt
import streamlit as st

import ui
import core
import clients as clientlib

ui.configure("Clients")
data = ui.load_data()
clients, visits = data["clients"], data["visits"]

st.title("👥 Client Database")
st.caption("Every person and business you serve — with lifetime value, last visit, "
           "and how they found you.")

# ----- KPIs ------------------------------------------------------------------
active = int((clients["status"] == "Active").sum())
repeat = int((clients["visits"] >= 2).sum())
ltv = clients["lifetime_value"].sum()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total clients", len(clients))
k2.metric("Active", active)
k3.metric("Repeat clients", repeat)
k4.metric("Total lifetime value", core.money(ltv))
st.divider()

tab_dir, tab_detail, tab_lapsed, tab_add = st.tabs(
    ["📇 Directory", "🔍 Client detail", "⏰ Re-engage", "➕ Add client"])

# ----- Directory -------------------------------------------------------------
with tab_dir:
    c1, c2, c3 = st.columns(3)
    q = c1.text_input("Search name")
    ctype = c2.multiselect("Type", sorted(clients["client_type"].unique()),
                           default=sorted(clients["client_type"].unique()))
    cstatus = c3.multiselect("Status", sorted(clients["status"].unique()),
                             default=sorted(clients["status"].unique()))
    view = clients[clients["client_type"].isin(ctype) & clients["status"].isin(cstatus)]
    if q:
        view = view[view["client_name"].str.contains(q, case=False, na=False)]

    st.dataframe(
        view[["client_name", "client_type", "city", "referral_label",
              "visits", "lifetime_value", "last_visit", "status"]]
        .sort_values("lifetime_value", ascending=False),
        hide_index=True, use_container_width=True,
        column_config={
            "client_name": "Client", "client_type": "Type", "city": "City",
            "referral_label": "Source / referred by",
            "visits": "Visits",
            "lifetime_value": st.column_config.NumberColumn("Lifetime $", format="$%d"),
            "last_visit": st.column_config.DateColumn("Last visit"),
            "status": "Status",
        },
    )
    st.caption(f"{len(view)} of {len(clients)} clients shown.")

# ----- Client detail ---------------------------------------------------------
with tab_detail:
    names = clients.sort_values("client_name")["client_name"].tolist()
    pick = st.selectbox("Choose a client", names)
    row = clients[clients["client_name"] == pick].iloc[0]

    d1, d2, d3 = st.columns(3)
    d1.metric("Lifetime value", core.money(row["lifetime_value"]))
    d2.metric("Visits", int(row["visits"]))
    last = row["last_visit"]
    d3.metric("Last visit", last.date().isoformat() if last is not None and str(last) != "NaT" else "—")

    st.markdown(
        f"**Type:** {row['client_type']}  ·  **Status:** {row['status']}  \n"
        f"**Phone:** {row.get('phone', '') or '—'}  ·  **Email:** {row.get('email', '') or '—'}  \n"
        f"**Address:** {row.get('street', '')}, {row['city']}, {row['state']}  \n"
        f"**Source:** {row['referral_label']}  ·  **Acquired:** {row['acquisition_date']}")

    st.subheader("Visit history")
    hist = clientlib.visit_history(row["client_id"], visits)
    if len(hist):
        st.dataframe(hist, hide_index=True, use_container_width=True,
                     column_config={"date": st.column_config.DateColumn("Date"),
                                    "fee": st.column_config.NumberColumn("Fee", format="$%d")})
    else:
        st.info("No visits logged for this client yet.")
    st.caption("Draft a follow-up email for this client on the **Follow-up Emails** page.")

# ----- Re-engage lapsed ------------------------------------------------------
with tab_lapsed:
    st.subheader("Clients due for a check-in")
    days = st.slider("Not seen in at least (days)", 30, 365, 120, 15)
    lapsed = clientlib.lapsed_clients(clients, days)
    st.write(f"**{len(lapsed)}** past clients haven't been seen in {days}+ days "
             f"— worth a friendly re-engagement email.")
    st.dataframe(
        lapsed[["client_name", "city", "visits", "lifetime_value", "days_since_visit"]],
        hide_index=True, use_container_width=True,
        column_config={
            "client_name": "Client", "visits": "Visits",
            "lifetime_value": st.column_config.NumberColumn("Lifetime $", format="$%d"),
            "days_since_visit": "Days since visit"},
    )

# ----- Add client ------------------------------------------------------------
with tab_add:
    st.subheader("Add a new client")
    with st.form("add_client", clear_on_submit=True):
        a1, a2 = st.columns(2)
        name = a1.text_input("Name *")
        ctype = a2.selectbox("Type", ["Individual", "Business"])
        phone = a1.text_input("Phone")
        email = a2.text_input("Email")
        street = a1.text_input("Street address")
        city = a2.selectbox("City", sorted(clients["city"].unique()))
        src = a1.selectbox("Acquisition source",
                           ["Online booking", "Google search", "Repeat client",
                            "Word of mouth", "Notary directory", "Partner referral"])
        status = a2.selectbox("Status", ["Active", "Lead", "Inactive"])
        submitted = st.form_submit_button("Add client")
        if submitted:
            if not name.strip():
                st.error("Name is required.")
            else:
                raw = core.load_clients()
                cid = core.next_id(raw, "client_id", "C", 3)
                place = {"Nashville": (36.165, -86.784)}.get(city, (36.0, -86.7))
                core.append_client({
                    "client_id": cid, "client_name": name.strip(),
                    "client_type": ctype, "phone": phone, "email": email,
                    "street": street, "city": city, "county": "", "state": "TN",
                    "latitude": place[0], "longitude": place[1],
                    "referred_by_partner_id": "", "acquisition_source": src,
                    "acquisition_date": dt.date.today().isoformat(),
                    "status": status, "notes": "",
                })
                ui.refresh()
                st.success(f"Added {name} as {cid}. Refresh or revisit to see updates.")

ui.sidebar_note()
