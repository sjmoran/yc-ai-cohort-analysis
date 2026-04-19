"""
Chart generation.

All charts are saved to outputs/charts/ as PNG. Styling leans readable over
fancy — sensible colors, legends placed out of data, minimal chartjunk.
"""
from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

plt.rcParams.update({
    "figure.figsize": (11, 6),
    "figure.dpi": 130,
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "legend.frameon": False,
})

_PALETTE = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
    "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
    "#4c72b0", "#dd8452", "#55a467", "#c44e52", "#8172b3",
    "#937860", "#da8bc3",
]


def _order_cohorts(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values("cohort_order")


def stacked_area_axis(axis_shares: pd.DataFrame, axis: str, outdir: Path,
                      top_n: int = 8):
    """Stacked area of top-N labels by total volume; everything else collapsed."""
    pivot = axis_shares.pivot_table(
        index="cohort_order", columns=axis, values="share", fill_value=0.0
    )
    # pick top N by total share
    totals = pivot.sum(axis=0).sort_values(ascending=False)
    top = totals.head(top_n).index.tolist()
    remainder = [c for c in pivot.columns if c not in top]
    if remainder:
        # Fold the remainder into the "Other" band. If "Other" is already a
        # top-N taxonomy label, merge into the existing column to avoid
        # duplicate legend entries; otherwise append a new "Other" column.
        if "Other" in top:
            pivot["Other"] = pivot["Other"] + pivot[remainder].sum(axis=1)
            pivot = pivot[top]
        else:
            pivot["Other"] = pivot[remainder].sum(axis=1)
            pivot = pivot[top + ["Other"]]
    else:
        pivot = pivot[top]

    batches = (
        axis_shares[["cohort_order", "yc_batch"]].drop_duplicates()
        .sort_values("cohort_order")["yc_batch"].tolist()
    )

    fig, ax = plt.subplots()
    x = list(pivot.index)
    colors = _PALETTE[: len(pivot.columns)]
    ax.stackplot(x, pivot.T.values, labels=pivot.columns, colors=colors, alpha=0.85)
    ax.set_title(f"{axis.replace('_',' ').title()} — share of AI cohort over time")
    ax.set_ylabel("Share of AI companies in cohort")
    ax.set_xticks(x)
    ax.set_xticklabels(batches, rotation=30, ha="right")
    ax.set_ylim(0, 1.0)
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8)
    fig.tight_layout()
    fig.savefig(outdir / f"stacked_area_{axis}.png", bbox_inches="tight")
    plt.close(fig)


def bump_chart(axis_shares: pd.DataFrame, axis: str, outdir: Path, top_n: int = 10):
    """Rank changes over time for the top-N labels.

    Right-edge labels are de-overlapped: any two labels whose final y-values are
    closer than a minimum vertical spacing get nudged apart, with a thin
    connector line drawn from the true endpoint to the offset label position.
    """
    pivot = axis_shares.pivot_table(
        index=axis, columns="cohort_order", values="share", fill_value=0.0
    )
    top = pivot.sum(axis=1).sort_values(ascending=False).head(top_n).index.tolist()
    pivot = pivot.loc[top]
    ranks = pivot.rank(ascending=False, method="min")

    batches = (
        axis_shares[["cohort_order", "yc_batch"]].drop_duplicates()
        .sort_values("cohort_order")["yc_batch"].tolist()
    )

    fig, ax = plt.subplots(figsize=(12, 7))
    cols = sorted(ranks.columns)

    # Draw the rank lines first, record endpoint metadata for label placement.
    label_info = []
    for i, label in enumerate(ranks.index):
        ys = [ranks.loc[label, c] for c in cols]
        color = _PALETTE[i % len(_PALETTE)]
        ax.plot(cols, ys, marker="o", linewidth=2.2, color=color)
        label_info.append({"label": label, "final_y": ys[-1], "color": color})

    # De-overlap in y: iterate ascending (which, with an inverted axis, is
    # top-to-bottom on screen), nudging down when the gap is too small.
    min_spacing = 0.75
    label_info.sort(key=lambda d: d["final_y"])
    placed = []
    for info in label_info:
        y = info["final_y"]
        if placed and y - placed[-1]["placed_y"] < min_spacing:
            y = placed[-1]["placed_y"] + min_spacing
        info["placed_y"] = y
        placed.append(info)

    x_end = cols[-1]
    x_off = (cols[-1] - cols[0]) * 0.015  # small horizontal gap for the label
    for info in placed:
        if abs(info["placed_y"] - info["final_y"]) > 1e-6:
            # connector from true endpoint to offset label anchor
            ax.plot(
                [x_end, x_end + x_off],
                [info["final_y"], info["placed_y"]],
                color=info["color"], linewidth=0.8, alpha=0.55,
            )
        ax.text(x_end + x_off, info["placed_y"], f"  {info['label']}",
                va="center", fontsize=9, color=info["color"])

    ax.invert_yaxis()
    ax.set_title(f"Rank over time — top {top_n} {axis.replace('_',' ')}s")
    ax.set_ylabel("Rank (1 = largest share)")
    ax.set_xticks(cols)
    ax.set_xticklabels(batches, rotation=30, ha="right")
    ax.set_yticks(range(1, top_n + 1))
    # Extend x-axis a hair so labels aren't clipped by tight_layout.
    ax.set_xlim(cols[0] - 0.1, cols[-1] + (cols[-1] - cols[0]) * 0.22)
    fig.tight_layout()
    fig.savefig(outdir / f"bump_{axis}.png", bbox_inches="tight")
    plt.close(fig)


def heatmap_em_vs_ap(df: pd.DataFrame, outdir: Path):
    ai = df[df["is_ai"]]
    ct = pd.crosstab(ai["end_market"], ai["ai_pattern"])
    fig, ax = plt.subplots(figsize=(11, 8))
    data = ct.values
    im = ax.imshow(data, aspect="auto", cmap="viridis")
    ax.set_xticks(range(len(ct.columns)))
    ax.set_xticklabels(ct.columns, rotation=40, ha="right")
    ax.set_yticks(range(len(ct.index)))
    ax.set_yticklabels(ct.index)
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            v = data[i, j]
            if v > 0:
                ax.text(j, i, str(v), ha="center", va="center",
                        color="white" if v > data.max() / 2 else "black",
                        fontsize=8)
    ax.set_title("End market × AI pattern (all recent AI cohorts)")
    fig.colorbar(im, ax=ax, label="count")
    fig.tight_layout()
    fig.savefig(outdir / "heatmap_end_market_x_ai_pattern.png", bbox_inches="tight")
    plt.close(fig)


def term_trend_chart(term_long: pd.DataFrame, outdir: Path, focus_terms=None):
    focus_terms = focus_terms or [
        "agent", "copilot", "workflow", "automation", "voice",
        "compliance", "enterprise", "vertical", "horizontal",
        "services", "replaces headcount", "human-in-the-loop",
        "infrastructure", "evaluation", "rag", "mcp",
    ]
    df = term_long[term_long["term"].isin(focus_terms)].copy()
    pivot = df.pivot_table(
        index="cohort_order", columns="term", values="mentioning_share", fill_value=0.0
    )
    batches = (
        term_long[["cohort_order", "yc_batch"]].drop_duplicates()
        .sort_values("cohort_order")["yc_batch"].tolist()
    )
    fig, ax = plt.subplots(figsize=(12, 7))
    for i, term in enumerate(pivot.columns):
        ax.plot(pivot.index, pivot[term], marker="o",
                label=term, color=_PALETTE[i % len(_PALETTE)], linewidth=1.8)
    ax.set_title("Buzzword usage share per cohort (AI companies only)")
    ax.set_ylabel("Share of AI companies whose description contains term")
    ax.set_xticks(pivot.index)
    ax.set_xticklabels(batches, rotation=30, ha="right")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8)
    fig.tight_layout()
    fig.savefig(outdir / "term_trends.png", bbox_inches="tight")
    plt.close(fig)


def vertical_vs_horizontal_chart(metrics: pd.DataFrame, outdir: Path):
    fig, ax = plt.subplots()
    x = metrics["cohort_order"]
    ax.plot(x, metrics["share_appears_vertical"], marker="o",
            label="vertical", color=_PALETTE[0], linewidth=2)
    ax.plot(x, metrics["share_appears_horizontal"], marker="o",
            label="horizontal", color=_PALETTE[1], linewidth=2)
    ax.set_title("Vertical vs horizontal positioning of AI companies")
    ax.set_ylabel("Share of AI companies in cohort")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics["yc_batch"], rotation=30, ha="right")
    ax.legend()
    fig.tight_layout()
    fig.savefig(outdir / "vertical_vs_horizontal.png", bbox_inches="tight")
    plt.close(fig)


def signals_over_time(metrics: pd.DataFrame, outdir: Path):
    focus = [
        ("share_mentions_agents", "agent"),
        ("share_mentions_workflow", "workflow"),
        ("share_mentions_automation", "automation"),
        ("share_mentions_compliance", "compliance"),
        ("share_mentions_voice", "voice"),
        ("share_mentions_on_prem", "on-prem"),
        ("share_mentions_private", "private deploy"),
        ("share_mentions_replace_job", "replaces role"),
        ("share_services_angle", "services-heavy"),
        ("share_labor_replacement_angle", "labor replacement"),
    ]
    fig, ax = plt.subplots(figsize=(12, 7))
    x = metrics["cohort_order"]
    for i, (col, label) in enumerate(focus):
        if col in metrics.columns:
            ax.plot(x, metrics[col], marker="o", label=label,
                    color=_PALETTE[i % len(_PALETTE)], linewidth=2)
    ax.set_title("Key product-signal shares per cohort (AI companies only)")
    ax.set_ylabel("Share of AI companies")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics["yc_batch"], rotation=30, ha="right")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8)
    fig.tight_layout()
    fig.savefig(outdir / "signal_trends.png", bbox_inches="tight")
    plt.close(fig)


def founder_vs_startup_matrix(df: pd.DataFrame, outdir: Path):
    """For AI companies: share with each founder signal, broken down by product_layer."""
    ai = df[df["is_ai"]].copy()
    founder_cols = [
        "any_ex_big_tech", "any_research_ml", "any_operator_gtm",
        "any_domain_expert", "any_repeat_founder", "any_enterprise_bg",
        "any_regulated_bg",
    ]
    label_cols = ["product_layer"]
    grouped = ai.groupby(label_cols)[founder_cols].mean()
    fig, ax = plt.subplots(figsize=(11, 7))
    im = ax.imshow(grouped.values, aspect="auto", cmap="magma")
    ax.set_xticks(range(len(founder_cols)))
    ax.set_xticklabels([c.replace("any_", "") for c in founder_cols],
                       rotation=30, ha="right")
    ax.set_yticks(range(len(grouped.index)))
    ax.set_yticklabels(grouped.index)
    for i in range(grouped.shape[0]):
        for j in range(grouped.shape[1]):
            v = grouped.values[i, j]
            ax.text(j, i, f"{v*100:.0f}", ha="center", va="center",
                    color="white" if v > 0.5 else "black", fontsize=8)
    ax.set_title("Founder background × product layer (share of AI companies, %)")
    fig.colorbar(im, ax=ax, label="share with signal")
    fig.tight_layout()
    fig.savefig(outdir / "founder_vs_product_layer.png", bbox_inches="tight")
    plt.close(fig)


def ai_share_chart(metrics: pd.DataFrame, outdir: Path):
    fig, ax = plt.subplots()
    x = metrics["cohort_order"]
    ax.bar(x, metrics["total_companies"], color=_PALETTE[7], alpha=0.35,
           label="total companies")
    ax.bar(x, metrics["ai_companies"], color=_PALETTE[0], label="AI companies")
    ax.set_title("Cohort size and AI-company count")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics["yc_batch"], rotation=30, ha="right")
    ax.set_ylabel("Companies")
    ax.legend()
    # Secondary axis for share
    ax2 = ax.twinx()
    ax2.plot(x, metrics["ai_share"], color=_PALETTE[3], marker="o",
             linewidth=2, label="AI share")
    ax2.set_ylabel("AI share of cohort", color=_PALETTE[3])
    ax2.tick_params(axis="y", labelcolor=_PALETTE[3])
    ax2.set_ylim(0, 1)
    ax2.grid(False)
    fig.tight_layout()
    fig.savefig(outdir / "ai_share_over_time.png", bbox_inches="tight")
    plt.close(fig)
