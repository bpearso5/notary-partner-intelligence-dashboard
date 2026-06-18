"""
Report generation for outreach.

Produces the two things a notary actually acts on:
  - next_best_actions(): a prioritized, contactable call list
  - category_summary(): a quick rollup of where the opportunity is
Both return Markdown so they display in the app and download cleanly.
"""

from __future__ import annotations
import pandas as pd

READY_STATUSES = ["Ready to contact", "Research only", "Follow-up needed"]


def next_best_actions(df: pd.DataFrame, top: int = 15) -> str:
    """High-scoring partners that are contactable and not yet won/dismissed."""
    pool = df[
        (df["partnership_score"] >= 55) &
        (df["outreach_status"].isin(READY_STATUSES)) &
        (df["phone"].fillna("").astype(str).str.strip() != "")
    ].sort_values("partnership_score", ascending=False).head(top)

    if pool.empty:
        return "# Next Best Outreach Actions\n\nNo contactable, high-priority targets in the current view."

    rows = "\n".join(
        f"| {r['org_name']} | {r['category']} | {r['city']} | {r['partnership_score']} | "
        f"{r['phone']} | {r['outreach_status']} |"
        for _, r in pool.iterrows()
    )
    return f"""# Next Best Outreach Actions
**Top {len(pool)} contactable targets, highest score first**

| Organization | Category | City | Score | Phone | Status |
|---|---|---|---|---|---|
{rows}

*Reminder: verify each listing's public contact info before reaching out.*
"""


def category_summary(df: pd.DataFrame) -> str:
    g = (df.groupby("category")
         .agg(partners=("org_name", "count"),
              avg_score=("partnership_score", "mean"),
              high_priority=("priority_tier", lambda s: (s.str.startswith("A")).sum()))
         .sort_values("avg_score", ascending=False).reset_index())
    rows = "\n".join(
        f"| {r['category']} | {int(r['partners'])} | {r['avg_score']:.0f} | {int(r['high_priority'])} |"
        for _, r in g.iterrows()
    )
    return f"""# Opportunity by Category
**{len(df)} partners · avg score {df['partnership_score'].mean():.0f}**

| Category | Partners | Avg score | High-priority |
|---|---|---|---|
{rows}
"""


if __name__ == "__main__":
    import pathlib, scoring
    data = scoring.apply_scoring(pd.read_csv(pathlib.Path(__file__).resolve().parents[1] / "data" / "partners.csv"))
    print(next_best_actions(data)[:500])
