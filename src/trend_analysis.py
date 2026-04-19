"""
Cohort-level metrics, deltas, emerging categories, language drift,
and wedge/expansion inference.

Core outputs:
  * cohort_metrics.csv   — one row per cohort with totals, shares, means
  * trend_deltas.csv     — label x cohort_pair percentage-point deltas + momentum
  * term_frequencies.csv — buzzword normalized frequency per cohort
  * wedge_analysis.csv   — per-company inferred wedge, workflow, expansion
  * emerging.csv         — emergent categories (big recent share, low earlier)
"""
from __future__ import annotations

import logging
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Cohort metrics
# --------------------------------------------------------------------------- #
AXES = ["end_market", "product_layer", "ai_pattern", "buyer", "wedge"]
BINARY_COLS = [
    "is_b2b", "is_b2c",
    "mentions_agents", "mentions_copilot", "mentions_workflow",
    "mentions_automation", "mentions_compliance", "mentions_security",
    "mentions_on_prem", "mentions_private", "mentions_voice",
    "mentions_multimodal", "mentions_eval", "mentions_finetune",
    "mentions_rag", "mentions_enterprise", "mentions_smb",
    "mentions_api", "mentions_replace_job",
    "regulated_industry",
    "appears_vertical", "appears_horizontal",
    "services_angle", "labor_replacement_angle", "developer_tooling_angle",
    "any_ex_big_tech", "any_research_ml", "any_operator_gtm",
    "any_domain_expert", "any_repeat_founder", "any_enterprise_bg",
    "any_regulated_bg",
]


def compute_cohort_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """One row per cohort with totals, AI share, axis shares, binary shares."""
    rows = []
    cohorts = (
        df[["yc_batch", "cohort_order"]].drop_duplicates()
        .sort_values("cohort_order")
    )
    for _, c in cohorts.iterrows():
        cohort = c["yc_batch"]
        order = c["cohort_order"]
        sub = df[df["yc_batch"] == cohort]
        ai = sub[sub["is_ai"]]
        row = {
            "yc_batch": cohort,
            "cohort_order": order,
            "total_companies": len(sub),
            "ai_companies": len(ai),
            "ai_share": len(ai) / len(sub) if len(sub) else 0.0,
            "ai_mean_team_size": ai["team_size"].astype(float).mean(),
        }
        # Binary shares (computed on AI companies only)
        for col in BINARY_COLS:
            if col in ai.columns:
                row[f"share_{col}"] = ai[col].astype(bool).mean() if len(ai) else 0.0
        rows.append(row)
    return pd.DataFrame(rows).sort_values("cohort_order").reset_index(drop=True)


def compute_axis_shares(df: pd.DataFrame, axis: str) -> pd.DataFrame:
    """Long-format: one row per (cohort, label) with share & count."""
    ai = df[df["is_ai"]].copy()
    grp = ai.groupby(["cohort_order", "yc_batch", axis]).size().rename("count").reset_index()
    totals = ai.groupby("cohort_order").size().rename("total").reset_index()
    out = grp.merge(totals, on="cohort_order")
    out["share"] = out["count"] / out["total"]
    return out.sort_values(["cohort_order", "share"], ascending=[True, False])


# --------------------------------------------------------------------------- #
# Deltas and momentum
# --------------------------------------------------------------------------- #
def compute_deltas(axis_shares: pd.DataFrame, axis: str) -> pd.DataFrame:
    """For each label, diff between most-recent and earliest cohort, plus
    a simple "momentum score" = slope of share vs cohort_order."""
    pivot = (
        axis_shares.pivot_table(
            index=axis, columns="cohort_order", values="share", fill_value=0.0
        )
    )
    cohort_cols = sorted(pivot.columns)
    earliest, latest = cohort_cols[0], cohort_cols[-1]
    pivot["share_earliest"] = pivot[earliest]
    pivot["share_latest"] = pivot[latest]
    pivot["pp_delta"] = (pivot["share_latest"] - pivot["share_earliest"]) * 100.0
    pivot["growth_ratio"] = pivot.apply(
        lambda r: (r["share_latest"] / r["share_earliest"])
        if r["share_earliest"] > 0 else float("inf"),
        axis=1,
    )

    # Momentum: linear slope of share across cohorts (OLS, no intercept mattering)
    import numpy as np
    cohort_x = list(cohort_cols)
    def slope(row):
        ys = [row[c] for c in cohort_x]
        xs = cohort_x
        if len(xs) < 2:
            return 0.0
        x = sum(xs) / len(xs)
        y = sum(ys) / len(ys)
        num = sum((xi - x) * (yi - y) for xi, yi in zip(xs, ys))
        den = sum((xi - x) ** 2 for xi in xs)
        return num / den if den else 0.0
    pivot["momentum"] = pivot.apply(slope, axis=1)

    # Rank within each cohort
    ranks = (
        axis_shares.assign(
            rank=axis_shares.groupby("cohort_order")["share"]
            .rank(method="min", ascending=False)
        )
    )
    rank_pivot = ranks.pivot_table(
        index=axis, columns="cohort_order", values="rank", fill_value=None
    )
    rank_pivot.columns = [f"rank_{int(c)}" for c in rank_pivot.columns]
    merged = pivot.merge(rank_pivot, left_index=True, right_index=True)
    merged["axis"] = axis
    return merged.reset_index().sort_values("pp_delta", ascending=False)


def compute_emerging(axis_shares: pd.DataFrame, axis: str,
                     min_recent_share: float = 0.05) -> pd.DataFrame:
    """Emerging = in recent cohort(s) at >= min_recent_share but had ~0 earlier."""
    pivot = axis_shares.pivot_table(
        index=axis, columns="cohort_order", values="share", fill_value=0.0
    )
    cols = sorted(pivot.columns)
    if len(cols) < 3:
        return pd.DataFrame()
    early = cols[: max(1, len(cols) // 2)]
    late = cols[-max(1, len(cols) // 2):]
    early_avg = pivot[early].mean(axis=1)
    late_avg = pivot[late].mean(axis=1)
    emerging_score = late_avg - early_avg
    out = pd.DataFrame({
        axis: pivot.index,
        "early_avg_share": early_avg.values,
        "late_avg_share": late_avg.values,
        "emerging_score": emerging_score.values,
    })
    out = out[(out["late_avg_share"] >= min_recent_share) &
              (out["emerging_score"] > 0)]
    out = out.sort_values("emerging_score", ascending=False).reset_index(drop=True)
    out["axis"] = axis
    return out


# --------------------------------------------------------------------------- #
# Buzzword / language drift
# --------------------------------------------------------------------------- #
def compute_term_frequencies(
    df: pd.DataFrame, buzzwords: dict[str, list[str]]
) -> pd.DataFrame:
    ai = df[df["is_ai"]].copy()
    ai["text"] = (
        ai["company_name"].fillna("") + " " +
        ai["tagline"].fillna("") + " " +
        ai["full_description"].fillna("") + " " +
        ai["launch_post_text"].fillna("")
    ).str.lower()

    rows = []
    for (order, batch), g in ai.groupby(["cohort_order", "yc_batch"]):
        n = len(g)
        for term, needles in buzzwords.items():
            count = sum(
                int(any(nd in t for nd in needles)) for t in g["text"]
            )
            rows.append({
                "cohort_order": order,
                "yc_batch": batch,
                "term": term,
                "n_companies": n,
                "mentioning_count": count,
                "mentioning_share": count / n if n else 0.0,
            })
    out = pd.DataFrame(rows)
    # also compute per-term trend
    pivot = out.pivot_table(
        index="term", columns="cohort_order", values="mentioning_share", fill_value=0.0
    )
    cols = sorted(pivot.columns)
    pivot["earliest"] = pivot[cols[0]]
    pivot["latest"] = pivot[cols[-1]]
    pivot["pp_delta"] = (pivot["latest"] - pivot["earliest"]) * 100
    pivot = pivot.reset_index()
    return out, pivot.sort_values("pp_delta", ascending=False)


# --------------------------------------------------------------------------- #
# Wedge / expansion inference
# --------------------------------------------------------------------------- #
WEDGE_HINTS = [
    # (regex, initial wedge, likely expansion)
    (r"ap automation|accounts payable", "AP automation", "broader accounting ops"),
    (r"accounts receivable|ar automation", "AR automation", "broader accounting ops"),
    (r"code review", "Code review copilot", "broader dev workflow orchestration"),
    (r"pull request|pr review", "PR review assistant", "broader dev workflow orchestration"),
    (r"contract review", "Contract review", "broader legal ops platform"),
    (r"due diligence", "Due diligence automation", "broader M&A/legal ops"),
    (r"prior authorization|prior auth", "Prior auth automation", "broader payer/provider ops"),
    (r"claims", "Claims processing", "broader healthcare admin platform"),
    (r"support ticket|customer support", "Support copilot", "full customer support automation"),
    (r"sdr|outbound|cold email", "AI SDR / outbound", "broader revenue operations"),
    (r"recruit|applicant tracking|ats", "Sourcing copilot", "broader talent/HR ops"),
    (r"onboarding", "Onboarding automation", "broader HR ops"),
    (r"voice agent|ai phone|call center", "Voice agent", "full contact center replacement"),
    (r"knowledge base|ask questions over", "Knowledge chatbot", "enterprise search / knowledge layer"),
    (r"document|invoice extraction|ocr", "Document extraction", "broader BPO replacement"),
    (r"compliance|soc 2|hipaa audit", "Compliance automation", "broader governance platform"),
    (r"deploy agents|agent platform|build agents", "Agent builder", "horizontal agent infrastructure"),
    (r"fine-tune|model hosting|inference platform", "Model infra", "vertical model product"),
    (r"eval|evaluation", "LLM evals", "observability + governance layer"),
    (r"security|pentest|red team", "Security tool", "broader cyber ops platform"),
    (r"forecast|scheduling", "Forecasting tool", "decision support platform"),
    (r"data labeling|annotation|synthetic data", "Training data", "vertical model ops"),
    (r"ai sdr", "AI SDR", "AI-native sales team replacement"),
    (r"ai analyst", "AI analyst", "AI-native analyst team replacement"),
    (r"ai recruiter", "AI recruiter", "AI-native recruiting firm"),
    (r"ai accountant", "AI accountant", "AI-native accounting firm"),
    (r"ai paralegal", "AI paralegal", "AI-native law firm"),
    (r"accounting firm|bookkeeping", "AI bookkeeping", "AI-native accounting firm"),
]


def infer_wedge(rec: dict) -> dict[str, Any]:
    text = " ".join(
        str(rec.get(k) or "") for k in
        ("company_name", "tagline", "full_description", "launch_post_text")
    ).lower()
    for pat, initial, expansion in WEDGE_HINTS:
        if re.search(pat, text):
            return {
                "initial_wedge": initial,
                "target_workflow": pat,
                "likely_expansion": expansion,
            }
    return {
        "initial_wedge": None,
        "target_workflow": None,
        "likely_expansion": None,
    }


def attach_wedge(records: list[dict]) -> pd.DataFrame:
    out = []
    for r in records:
        w = infer_wedge(r)
        out.append({
            "company_name": r.get("company_name"),
            "yc_batch": r.get("yc_batch"),
            "cohort_order": r.get("cohort_order"),
            "is_ai": r.get("is_ai"),
            "end_market": r.get("end_market"),
            "product_layer": r.get("product_layer"),
            "ai_pattern": r.get("ai_pattern"),
            "tagline": r.get("tagline"),
            **w,
        })
    return pd.DataFrame(out)
