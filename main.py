"""
End-to-end orchestrator.

Usage:
    python main.py                    # full run, re-using scraper cache
    python main.py --no-cache         # re-scrape everything
    python main.py --skip-scrape      # use existing data/processed/raw_companies.json
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
from pathlib import Path

import pandas as pd
import yaml

from src.scrape_yc import scrape_all
from src.classify_ai import classify_all
from src.founder_analysis import attach_founder_signals
from src.trend_analysis import (
    AXES,
    compute_axis_shares,
    compute_cohort_metrics,
    compute_deltas,
    compute_emerging,
    compute_term_frequencies,
    attach_wedge,
)
from src.visualize import (
    ai_share_chart,
    bump_chart,
    founder_vs_startup_matrix,
    heatmap_em_vs_ap,
    signals_over_time,
    stacked_area_axis,
    term_trend_chart,
    vertical_vs_horizontal_chart,
)
from src.report import build_report


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
log = logging.getLogger("main")

ROOT = Path(__file__).parent
CONFIG = ROOT / "config"
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
OUT_CHARTS = OUT / "charts"
OUT_TABLES = OUT / "tables"
OUT_ANALYSIS = OUT


def _records_to_flat_row(r: dict) -> dict:
    """Make a dict friendly for a wide DataFrame row (collapse lists/dicts)."""
    row = {k: v for k, v in r.items()
           if not isinstance(v, (list, dict))}
    row["tags"] = "|".join(r.get("tags") or [])
    row["tags_highlighted"] = "|".join(r.get("tags_highlighted") or [])
    row["industries"] = "|".join(r.get("industries") or [])
    row["regions"] = "|".join(r.get("regions") or [])
    row["ai_reasons"] = "|".join(r.get("ai_reasons") or [])
    for col in ("end_market_hits", "product_layer_hits", "ai_pattern_hits",
                "buyer_hits", "wedge_hits"):
        if col in r:
            row[col] = "|".join(r.get(col) or [])
    row["founder_names"] = "|".join(
        (f.get("full_name") or "") for f in (r.get("founders") or [])
    )
    # compact launch post preview
    lp = r.get("launch_post_text") or ""
    row["launch_post_preview"] = lp[:600]
    row["has_launch_post"] = bool(lp)
    return row


def run(skip_scrape: bool = False, no_cache: bool = False):
    OUT_CHARTS.mkdir(parents=True, exist_ok=True)
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    DATA_PROC.mkdir(parents=True, exist_ok=True)

    raw_path = DATA_PROC / "raw_companies.json"

    # ---- scrape ----
    if not skip_scrape or not raw_path.exists():
        if no_cache:
            for p in DATA_RAW.glob("company_*.json"):
                p.unlink()
        log.info("scraping YC cohorts…")
        records = scrape_all(CONFIG / "cohorts.yaml", DATA_RAW)
        raw_path.write_text(json.dumps(records, indent=2))
    else:
        log.info("using cached %s", raw_path)
        records = json.loads(raw_path.read_text())
    log.info("loaded %d records", len(records))

    # ---- classify ----
    records = classify_all(records, CONFIG / "taxonomy.yaml", CONFIG / "keywords.yaml")
    log.info("classified %d records (AI: %d)",
             len(records), sum(1 for r in records if r.get("is_ai")))

    # ---- founder signals ----
    records, founder_rows = attach_founder_signals(records, CONFIG / "keywords.yaml")

    # ---- wedge inference ----
    wedge_df = attach_wedge(records)

    # ---- build flat DataFrames ----
    df_all = pd.DataFrame([_records_to_flat_row(r) for r in records])
    df_ai = df_all[df_all["is_ai"]].copy()
    df_founders = pd.DataFrame(founder_rows)

    # ---- save CSVs ----
    df_all.to_csv(OUT_TABLES / "raw_companies.csv", index=False)
    df_ai.to_csv(OUT_TABLES / "ai_companies.csv", index=False)
    df_all.to_csv(OUT_TABLES / "classified_ai_companies.csv", index=False)  # full including non-AI
    df_founders.to_csv(OUT_TABLES / "founder_signals.csv", index=False)
    wedge_df.to_csv(OUT_TABLES / "wedge_analysis.csv", index=False)

    # ---- cohort metrics + axis shares ----
    metrics = compute_cohort_metrics(df_all)
    metrics.to_csv(OUT_TABLES / "cohort_metrics.csv", index=False)

    axis_shares_by_axis: dict[str, pd.DataFrame] = {}
    all_deltas_frames = []
    emerging_frames = []
    for axis in AXES:
        shares = compute_axis_shares(df_all, axis)
        shares.to_csv(OUT_TABLES / f"axis_shares_{axis}.csv", index=False)
        deltas = compute_deltas(shares, axis)
        deltas.to_csv(OUT_TABLES / f"deltas_{axis}.csv", index=False)
        # Build a tidy long version for the combined trend_deltas table so
        # report.py can filter by `axis == "end_market"` cleanly.
        tidy = deltas.rename(columns={axis: "label"})[
            ["label", "share_earliest", "share_latest", "pp_delta",
             "growth_ratio", "momentum"]
        ].copy()
        tidy["axis"] = axis
        # Keep per-axis columns too so older report queries still work.
        tidy[axis] = deltas[axis].values
        all_deltas_frames.append(tidy)
        axis_shares_by_axis[axis] = shares
        em = compute_emerging(shares, axis)
        if not em.empty:
            em.to_csv(OUT_TABLES / f"emerging_{axis}.csv", index=False)
            emerging_frames.append(em)

    all_deltas = pd.concat(all_deltas_frames, ignore_index=True) if all_deltas_frames else pd.DataFrame()
    all_deltas.to_csv(OUT_TABLES / "trend_deltas.csv", index=False)

    emerging = (pd.concat(emerging_frames, ignore_index=True)
                if emerging_frames else pd.DataFrame())
    emerging.to_csv(OUT_TABLES / "emerging.csv", index=False)

    # ---- term frequencies ----
    keywords_cfg = yaml.safe_load((CONFIG / "keywords.yaml").read_text())
    term_long, term_summary = compute_term_frequencies(
        df_all, keywords_cfg["buzzwords"]
    )
    term_long.to_csv(OUT_TABLES / "term_frequencies.csv", index=False)
    term_summary.to_csv(OUT_TABLES / "term_frequencies_summary.csv", index=False)

    # ---- charts ----
    log.info("generating charts…")
    ai_share_chart(metrics, OUT_CHARTS)
    for axis in AXES:
        stacked_area_axis(axis_shares_by_axis[axis], axis, OUT_CHARTS)
        bump_chart(axis_shares_by_axis[axis], axis, OUT_CHARTS)
    heatmap_em_vs_ap(df_all, OUT_CHARTS)
    term_trend_chart(term_long, OUT_CHARTS)
    vertical_vs_horizontal_chart(metrics, OUT_CHARTS)
    signals_over_time(metrics, OUT_CHARTS)
    founder_vs_startup_matrix(df_all, OUT_CHARTS)

    # ---- narrative ----
    log.info("writing narrative…")
    build_report(
        OUT_ANALYSIS,
        df_classified=df_all,
        metrics=metrics,
        all_deltas=all_deltas,
        emerging=emerging,
        term_long=term_long,
        term_summary=term_summary,
    )

    log.info("DONE — see outputs/")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-scrape", action="store_true")
    ap.add_argument("--no-cache", action="store_true")
    args = ap.parse_args()
    run(skip_scrape=args.skip_scrape, no_cache=args.no_cache)
