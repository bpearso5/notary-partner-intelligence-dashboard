"""
AI-assisted follow-up email generator — The Notary PM
=====================================================
Drafts personalized outreach and follow-up emails from CRM context.

Two engines:
  * Built-in (default): a context-aware template engine that adapts the intent,
    tone, and specifics (referral counts, last visit, revenue) to the record —
    no API key, works fully offline.
  * Live LLM (optional): if the ``ANTHROPIC_API_KEY`` environment variable is
    set and the ``anthropic`` package is installed, ``generate()`` will ask
    Claude to write the email from the same structured context, then fall back
    to the built-in engine on any error.

Every draft is returned as {"subject": ..., "body": ...} so the UI can show and
copy them cleanly.
"""

from __future__ import annotations
import os
import textwrap
import pandas as pd

import core

SENDER_NAME = "Alex Rivera"
SENDER_TITLE = "Mobile Notary & Certified Loan Signing Agent"
SENDER_BUSINESS = "The Notary PM"
SENDER_PHONE = "(615) 555-0100"
SENDER_EMAIL = "alex@thenotarypm.example"

# The intents the built-in engine understands, in the order we auto-pick them.
PARTNER_INTENTS = [
    "Introduction / first contact",
    "Thank you for recent referrals",
    "Re-engage a quiet partner",
    "Warm check-in",
]
CLIENT_INTENTS = [
    "Thank you after a signing",
    "Re-engage a past client",
    "Ask for a review / referral",
]


def _signature() -> str:
    return (f"Warm regards,\n{SENDER_NAME}\n{SENDER_TITLE}, {SENDER_BUSINESS}\n"
            f"{SENDER_PHONE} · {SENDER_EMAIL}")


def _contact_first_name(row) -> str:
    name = row.get("contact_name", "")
    if pd.isna(name):
        name = ""
    name = str(name).strip()
    if name and name.lower() != "nan":
        return name.split()[0]
    return "there"


# --------------------------------------------------------------------------- #
# Intent auto-selection                                                        #
# --------------------------------------------------------------------------- #
def suggest_partner_intent(partner: pd.Series) -> str:
    referrals = int(partner.get("referrals", 0) or 0)
    days = partner.get("days_since_referral")
    status = str(partner.get("outreach_status", ""))
    if referrals == 0:
        return "Introduction / first contact" if status in (
            "Research only", "Ready to contact") else "Warm check-in"
    if pd.notna(days) and days is not None and days > 90:
        return "Re-engage a quiet partner"
    if referrals >= 1 and (pd.isna(days) or days <= 45):
        return "Thank you for recent referrals"
    return "Warm check-in"


def suggest_client_intent(client: pd.Series) -> str:
    visits = int(client.get("visits", 0) or 0)
    days = client.get("days_since_visit")
    if visits == 0:
        return "Thank you after a signing"
    if pd.notna(days) and days is not None and days > 120:
        return "Re-engage a past client"
    if pd.notna(days) and days is not None and days <= 21:
        return "Ask for a review / referral"
    return "Thank you after a signing"


# --------------------------------------------------------------------------- #
# Built-in template engine                                                     #
# --------------------------------------------------------------------------- #
def _partner_body(partner: pd.Series, intent: str) -> tuple[str, str]:
    org = partner.get("org_name", "your team")
    first = _contact_first_name(partner)
    group = str(partner.get("source_group", "")).lower()
    referrals = int(partner.get("referrals", 0) or 0)
    revenue = float(partner.get("referred_revenue", 0) or 0)

    if intent == "Introduction / first contact":
        subject = f"Mobile notary support for {org}"
        body = f"""Hi {first},

My name is {SENDER_NAME} and I run {SENDER_BUSINESS}, a mobile notary and
certified loan signing service covering the greater Nashville area. I work with
offices like {org} to handle notarizations on-site and after hours — so your
clients never have to leave to get documents signed.

A few ways I typically help partners in your space:
  • Same-day and evening/weekend mobile appointments
  • Loan signings, estate and POA documents, and general notary work
  • A single reliable contact, with confirmations sent back to your office

Would you be open to a quick 10-minute call to see if I could be a good backup
notary for {org}? I'd love to make your clients' signings effortless.

{_signature()}"""

    elif intent == "Thank you for recent referrals":
        vol = (f"the {referrals} client{'s' if referrals != 1 else ''} you've sent my way"
               if referrals else "your recent referral")
        subject = f"Thank you for trusting {SENDER_BUSINESS}"
        body = f"""Hi {first},

I wanted to personally thank you and the {org} team for {vol}. Every one of those
signings went smoothly, and it means a lot that you trust me with your clients.

Please know I'm always happy to accommodate rush, after-hours, or bedside
appointments — just send them my way and I'll take care of the rest. If it's
ever helpful, I can also drop off a few business cards or a quick reference sheet
for your front desk.

Thanks again for the partnership.

{_signature()}"""

    elif intent == "Re-engage a quiet partner":
        subject = f"Checking in — still here for {org}"
        body = f"""Hi {first},

It's been a little while since we last connected, and I wanted to make sure
{SENDER_BUSINESS} is still on your radar as your go-to mobile notary. Schedules
get busy, so I know referrals ebb and flow — no worries at all.

If anything has changed on your end, or if there's a better contact for signing
coordination, just let me know. And if you have clients who need documents
notarized on-site or after hours, I'm ready whenever you are.

Always glad to help {org} however I can.

{_signature()}"""

    else:  # Warm check-in
        subject = f"Quick hello from {SENDER_BUSINESS}"
        body = f"""Hi {first},

Just a quick note to say hello and let you know I'm here whenever {org} needs a
mobile notary. Whether it's a loan signing, an estate document, or a same-day
request, I'm happy to make it easy for your clients.

Is there anything I can do to be a better resource for your office this quarter?

{_signature()}"""

    if referrals and revenue and intent == "Thank you for recent referrals":
        body = body.replace(
            "went smoothly,",
            f"went smoothly (about {core.money(revenue)} in signings so far),")
    return subject, body


def _client_body(client: pd.Series, intent: str, last_service: str = "") -> tuple[str, str]:
    name = str(client.get("client_name", "there")).split()[0]
    svc = last_service or "your recent notarization"

    if intent == "Thank you after a signing":
        subject = "Thank you — your documents are all set"
        body = f"""Hi {name},

Thank you for choosing {SENDER_BUSINESS} for {svc}. It was a pleasure helping you,
and everything was completed and notarized correctly.

If you need anything else notarized down the road — or know someone who could use
a reliable mobile notary — I'm always just a call or text away at {SENDER_PHONE}.

{_signature()}"""

    elif intent == "Re-engage a past client":
        subject = "It's been a while — here if you need me"
        body = f"""Hi {name},

I hope you're doing well! It's been a while since I helped you with {svc}, and I
just wanted to check in. Life has a way of bringing up documents that need
notarizing — refinances, powers of attorney, travel or medical forms — and I'm
happy to come to you whenever that time comes.

Save my number ({SENDER_PHONE}) so I'm easy to find, and don't hesitate to reach
out.

{_signature()}"""

    else:  # Ask for a review / referral
        subject = "A quick favor?"
        body = f"""Hi {name},

I'm so glad I could help with {svc}! If you have a moment, a short online review
would mean the world to a small local business like mine — and it helps other
folks find a trustworthy mobile notary.

And of course, if you know anyone who needs documents signed, I'd be grateful for
the introduction. Thank you either way!

{_signature()}"""
    return subject, body


# --------------------------------------------------------------------------- #
# Optional live-LLM path                                                       #
# --------------------------------------------------------------------------- #
def _llm_generate(context: str, intent: str) -> dict | None:
    """Use Claude if a key + SDK are available; return None to fall back."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    try:
        import anthropic
        client = anthropic.Anthropic()
        prompt = textwrap.dedent(f"""\
            You are writing a short, warm, professional follow-up email on behalf of
            {SENDER_NAME}, a mobile notary at {SENDER_BUSINESS}. The goal is:
            "{intent}". Keep it under 160 words, friendly and specific, no fluff.

            Context about the recipient and relationship:
            {context}

            Return the email as:
            SUBJECT: <one line>
            <body, ending with a signature for {SENDER_NAME}>""")
        msg = client.messages.create(
            model="claude-opus-4-8", max_tokens=600,
            messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        subject, _, body = text.partition("\n")
        subject = subject.replace("SUBJECT:", "").strip()
        return {"subject": subject or intent, "body": body.strip(), "engine": "Claude (live)"}
    except Exception:
        return None


# --------------------------------------------------------------------------- #
# Public API                                                                   #
# --------------------------------------------------------------------------- #
def generate_for_partner(partner: pd.Series, intent: str | None = None) -> dict:
    intent = intent or suggest_partner_intent(partner)
    ctx = (f"Organization: {partner.get('org_name')}\n"
           f"Type: {partner.get('source_group')} ({partner.get('category')})\n"
           f"Contact: {partner.get('contact_name') or 'unknown'} "
           f"({partner.get('contact_role') or 'unknown role'})\n"
           f"Referrals sent so far: {int(partner.get('referrals', 0) or 0)}\n"
           f"Revenue from their referrals: {core.money(partner.get('referred_revenue', 0) or 0)}\n"
           f"Outreach status: {partner.get('outreach_status')}")
    live = _llm_generate(ctx, intent)
    if live:
        return {**live, "intent": intent}
    subject, body = _partner_body(partner, intent)
    return {"subject": subject, "body": body, "intent": intent, "engine": "Built-in template"}


def generate_for_client(client: pd.Series, intent: str | None = None,
                        last_service: str = "") -> dict:
    intent = intent or suggest_client_intent(client)
    ctx = (f"Client: {client.get('client_name')}\n"
           f"Visits: {int(client.get('visits', 0) or 0)}\n"
           f"Lifetime value: {core.money(client.get('lifetime_value', 0) or 0)}\n"
           f"Most recent service: {last_service or 'n/a'}")
    live = _llm_generate(ctx, intent)
    if live:
        return {**live, "intent": intent}
    subject, body = _client_body(client, intent, last_service)
    return {"subject": subject, "body": body, "intent": intent, "engine": "Built-in template"}


if __name__ == "__main__":
    import referrals
    parts = core.load_partners()
    vis = core.enrich_visits(core.load_visits(), parts)
    perf = referrals.blended_partnership_score(referrals.partner_performance(parts, vis))
    top = perf.sort_values("referrals", ascending=False).iloc[0]
    draft = generate_for_partner(top)
    print(f"[{draft['engine']}] intent={draft['intent']}")
    print("SUBJECT:", draft["subject"])
    print(draft["body"])
