"""Follow-up Emails — AI-assisted drafts for partners and clients."""
from __future__ import annotations
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import os
import streamlit as st

import ui
import emails

ui.configure("Follow-up Emails")
data = ui.load_data()
perf, clients, visits = data["perf"], data["clients"], data["visits"]

st.title("✉️ AI Follow-up Emails")
st.caption("Generate warm, personalized outreach from your CRM data — no blank page.")

live = bool(os.environ.get("ANTHROPIC_API_KEY"))
st.info(("🟢 Live mode: `ANTHROPIC_API_KEY` detected — drafts are written by Claude, "
         "with the built-in engine as fallback.") if live else
        ("✍️ Built-in engine: context-aware templates, fully offline. Set "
         "`ANTHROPIC_API_KEY` to have Claude write the drafts instead."))

mode = st.radio("Draft for", ["Referral partner", "Client"], horizontal=True)

if mode == "Referral partner":
    board = perf.sort_values("partnership_score", ascending=False)
    pick = st.selectbox("Partner", board["org_name"].tolist())
    row = board[board["org_name"] == pick].iloc[0]

    suggested = emails.suggest_partner_intent(row)
    intents = emails.PARTNER_INTENTS
    intent = st.selectbox("Intent", intents,
                          index=intents.index(suggested) if suggested in intents else 0)
    st.caption(f"Suggested intent for this partner: **{suggested}** · "
               f"{int(row.get('referrals', 0) or 0)} referrals · "
               f"status: {row.get('outreach_status')}")

    if st.button("✨ Generate email", type="primary"):
        draft = emails.generate_for_partner(row, intent)
        st.session_state["draft"] = draft

else:
    board = clients.sort_values("lifetime_value", ascending=False)
    pick = st.selectbox("Client", board["client_name"].tolist())
    row = board[board["client_name"] == pick].iloc[0]

    # Most recent service for this client, for a specific reference in the email.
    hist = visits[visits["client_id"] == row["client_id"]].sort_values("date", ascending=False)
    last_service = hist.iloc[0]["service_type"] if len(hist) else ""

    suggested = emails.suggest_client_intent(row)
    intents = emails.CLIENT_INTENTS
    intent = st.selectbox("Intent", intents,
                          index=intents.index(suggested) if suggested in intents else 0)
    st.caption(f"Suggested intent for this client: **{suggested}** · "
               f"{int(row.get('visits', 0) or 0)} visits · "
               f"last service: {last_service or 'n/a'}")

    if st.button("✨ Generate email", type="primary"):
        draft = emails.generate_for_client(row, intent, last_service)
        st.session_state["draft"] = draft

# ----- Show the draft --------------------------------------------------------
draft = st.session_state.get("draft")
if draft:
    st.divider()
    st.markdown(f"**Engine:** {draft['engine']} · **Intent:** {draft['intent']}")
    subject = st.text_input("Subject", draft["subject"])
    body = st.text_area("Body", draft["body"], height=380)
    full = f"Subject: {subject}\n\n{body}"
    st.download_button("⬇ Download draft (.txt)", full,
                       file_name="followup_email.txt", mime="text/plain")
    st.caption("Copy the text above into your email client, review it, and personalize "
               "before sending. Always follow CAN-SPAM and your local rules for outreach.")
else:
    st.caption("Pick a recipient and intent, then **Generate email**.")

ui.sidebar_note()
