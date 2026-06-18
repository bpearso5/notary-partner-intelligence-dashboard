"""
Notary-specific partner scoring model.

Turns the raw 1-5 fit criteria into a single 0-100 partnership score and a
priority tier. The weights are deliberately transparent and easy to change —
that adjustability is a selling point of the template.

Highest weight goes to *referral likelihood* and *notary need*, because a
partner who both needs notarizations and sends you clients is worth far more
than one that only scores well on convenience factors.
"""

from __future__ import annotations
import pandas as pd

# Weights must sum to 1.0. Edit these to re-tune the model.
WEIGHTS = {
    "referral_likelihood":    0.25,
    "notary_need":            0.22,
    "volume":                 0.13,
    "legal_estate_relevance": 0.10,
    "loan_signing_relevance": 0.10,
    "mobile_fit":             0.08,
    "proximity_fit":          0.07,
    "outreach_ease":          0.05,
}

TIER_THRESHOLDS = [(75, "A — High priority"), (55, "B — Medium priority"), (0, "C — Low priority")]


def score_row(row) -> float:
    """Weighted average of the 1-5 criteria, scaled to 0-100."""
    weighted = sum(row[c] * w for c, w in WEIGHTS.items())
    return round(weighted / 5 * 100, 1)


def tier_for(score: float) -> str:
    for threshold, label in TIER_THRESHOLDS:
        if score >= threshold:
            return label
    return "C — Low priority"


def apply_scoring(df: pd.DataFrame) -> pd.DataFrame:
    """Add partnership_score and priority_tier columns. Out-of-range criteria are
    clamped to 1-5 first so one bad value can't blow up the score."""
    df = df.copy()
    for c in WEIGHTS:
        df[c] = df[c].clip(lower=1, upper=5)
    df["partnership_score"] = df.apply(score_row, axis=1)
    df["priority_tier"] = df["partnership_score"].apply(tier_for)
    return df


if __name__ == "__main__":
    import pathlib
    data = pd.read_csv(pathlib.Path(__file__).resolve().parents[1] / "data" / "partners.csv")
    scored = apply_scoring(data)
    print(scored[["org_name", "category", "partnership_score", "priority_tier"]]
          .sort_values("partnership_score", ascending=False).head(10).to_string(index=False))
