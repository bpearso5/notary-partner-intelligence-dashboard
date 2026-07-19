"""Referral Tracker — who actually sends you work, and what it's worth."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import ui
import core
import referrals

ui.configure("Referral Tracker")
data = ui.load_data()
perf, visits = data["perf"], data["visits"]

st.title("📈 Referral Tracker")
st.caption("Attribution from your visit log — which partners and segments drive "
           "real jobs and revenue.")

split = referrals.attribution_split(visits)
partner_rev = float(split.loc[split["channel"] == "Partner referral", "revenue"].sum()) \
    if len(split) else 0.0
total_rev = float(split["revenue"].sum()) if len(split) else 0.0
active = int((perf["referrals"] > 0).sum())
top_group = referrals.source_group_rollup(perf, visits).sort_values("revenue", ascending=False)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Active referral partners", active)
k2.metric("Partner-driven revenue", core.money(partner_rev),
          f"{partner_rev / total_rev * 100:.0f}% of total" if total_rev else "—")
k3.metric("Referred jobs", int(split.loc[split["channel"] == "Partner referral", "jobs"].sum())
          if len(split) else 0)
k4.metric("Top segment", top_group.iloc[0]["source_group"] if len(top_group) else "—")
st.divider()

# ----- Segment performance ---------------------------------------------------
st.subheader("Referral performance by segment")
st.caption("Hospitals · Attorneys · Nursing homes · Realtors · Loan officers / title")
g = top_group.sort_values("revenue", ascending=True)
fig = px.bar(g, x="revenue", y="source_group", orientation="h", text="referrals",
             labels={"revenue": "Revenue from referrals ($)", "source_group": ""},
             height=360)
fig.update_traces(marker_color="#1B5E20", texttemplate="%{text} jobs", textposition="outside")
st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    top_group[["source_group", "active_partners", "referrals", "revenue", "avg_fee"]],
    hide_index=True, use_container_width=True,
    column_config={
        "source_group": "Segment", "active_partners": "Active partners",
        "referrals": "Jobs", "revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
        "avg_fee": st.column_config.NumberColumn("Avg fee", format="$%d")},
)
st.divider()

# ----- Partner leaderboard + attribution ------------------------------------
c1, c2 = st.columns([3, 2])
with c1:
    st.subheader("🏆 Partner leaderboard")
    board = perf[perf["referrals"] > 0].sort_values("referred_revenue", ascending=False)
    st.dataframe(
        board[["org_name", "source_group", "referrals", "referred_revenue",
               "days_since_referral", "partnership_score"]].head(20),
        hide_index=True, use_container_width=True,
        column_config={
            "org_name": "Partner", "source_group": "Segment", "referrals": "Jobs",
            "referred_revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
            "days_since_referral": "Days since last",
            "partnership_score": st.column_config.ProgressColumn(
                "Score", min_value=0, max_value=100, format="%d")},
    )

with c2:
    st.subheader("Partner vs. direct")
    if len(split):
        fig2 = px.pie(split, names="channel", values="revenue", hole=0.45, height=280,
                      color="channel",
                      color_discrete_map={"Partner referral": "#1B5E20", "Direct": "#9E9E9E"})
        fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0),
                           legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("⚠️ Cooling off")
    cold = board[board["days_since_referral"] > 90]
    if len(cold):
        st.write(f"{len(cold)} partner(s) haven't referred in 90+ days:")
        st.dataframe(cold[["org_name", "days_since_referral"]].head(8),
                     hide_index=True, use_container_width=True,
                     column_config={"org_name": "Partner",
                                    "days_since_referral": "Days"})
        st.caption("Draft a re-engagement email on the **Follow-up Emails** page.")
    else:
        st.success("No cooling-off partners. Nice work.")

ui.sidebar_note()
