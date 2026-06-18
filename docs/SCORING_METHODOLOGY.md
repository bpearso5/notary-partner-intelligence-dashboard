# Scoring Methodology

The model turns eight 1–5 fit criteria into a single **0–100 partnership score**
and a **priority tier (A / B / C)**. It is intentionally simple and transparent so
you can defend it in an interview and re-tune it for your own services.

## The criteria and weights

| Criterion | Weight | What it measures |
|---|---|---|
| Referral likelihood | 25% | How likely they are to send you clients |
| Notary need | 22% | How often their work needs notarizations |
| Volume | 13% | Organization size / client volume |
| Legal & estate relevance | 10% | Wills, trusts, property, probate documents |
| Loan signing relevance | 10% | Closings and loan packages |
| Mobile fit | 8% | Benefit from a notary who travels to them |
| Proximity fit | 7% | Distance within your service area |
| Outreach ease | 5% | Public contact info available |

Weights sum to 100%. **Why these two on top:** a partner who both *needs*
notarizations and *refers* clients is worth far more than one that merely scores
well on convenience. Edit the `WEIGHTS` dictionary in `src/scoring.py` to change them.

## How the score is calculated

```
weighted_average = Σ (criterion_score × weight)      # criterion_score is 1–5
partnership_score = weighted_average ÷ 5 × 100        # scaled to 0–100
```

## Priority tiers

| Tier | Score | Meaning |
|---|---|---|
| A — High priority | 75–100 | Contact first |
| B — Medium priority | 55–74 | Worthwhile, second wave |
| C — Low priority | 0–54 | Low effort / deprioritize |

## Built-in safeguard

Before scoring, any criterion outside 1–5 is clamped into range, so a single bad
data entry cannot distort a score. The original bad value is still caught and
shown on the **Data Quality** tab.
