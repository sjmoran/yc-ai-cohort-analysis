"""
Founder signal extraction.

For each founder in each company we inspect `founder_bio` against keyword
groups from `config/keywords.yaml::founder_signals` and produce a per-founder
dict of booleans. We then roll up to a per-company view (any founder with a
signal => company has it).

This is heuristic — bios are short and messy — but it's directionally
informative and fully transparent.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

log = logging.getLogger(__name__)

SIGNAL_KEYS = [
    "ex_big_tech",
    "research_ml",
    "operator_gtm",
    "domain_expert",
    "repeat_founder",
    "enterprise_bg",
    "regulated_bg",
]


def _match_any(text: str, needles: list[str]) -> list[str]:
    hits = []
    for n in needles:
        if n.lower() in text:
            hits.append(n.lower())
    return hits


def analyze_founder(bio: str, signal_keywords: dict) -> dict[str, Any]:
    if not bio:
        return {k: False for k in SIGNAL_KEYS} | {"hits": {}}
    txt = bio.lower()
    hits: dict[str, list[str]] = {}
    flags: dict[str, bool] = {}
    for key in SIGNAL_KEYS:
        needles = signal_keywords.get(key, [])
        matches = _match_any(txt, needles)
        hits[key] = matches
        flags[key] = bool(matches)
    return {**flags, "hits": hits}


def analyze_company_founders(rec: dict, signal_keywords: dict) -> dict[str, Any]:
    founders = rec.get("founders") or []
    per_founder = []
    for f in founders:
        bio = f.get("founder_bio") or ""
        signals = analyze_founder(bio, signal_keywords)
        per_founder.append({
            "full_name": f.get("full_name"),
            "title": f.get("title"),
            "bio": bio,
            **signals,
        })
    # Roll up: any founder has flag -> company has flag
    rollup = {f"any_{k}": any(pf.get(k) for pf in per_founder) for k in SIGNAL_KEYS}
    rollup["founder_count"] = len(founders)
    rollup["founders_with_bio"] = sum(1 for pf in per_founder if pf.get("bio"))
    return {"per_founder": per_founder, **rollup}


def attach_founder_signals(
    records: list[dict], keywords_path: Path
) -> tuple[list[dict], list[dict]]:
    cfg = yaml.safe_load(keywords_path.read_text())
    signal_keywords = cfg["founder_signals"]

    founder_rows: list[dict] = []
    for rec in records:
        fa = analyze_company_founders(rec, signal_keywords)
        for pf in fa["per_founder"]:
            founder_rows.append({
                "company_name": rec.get("company_name"),
                "yc_batch": rec.get("yc_batch"),
                "cohort_order": rec.get("cohort_order"),
                "is_ai": rec.get("is_ai"),
                "end_market": rec.get("end_market"),
                "product_layer": rec.get("product_layer"),
                "ai_pattern": rec.get("ai_pattern"),
                "founder_name": pf.get("full_name"),
                "title": pf.get("title"),
                "bio": pf.get("bio"),
                **{k: pf.get(k) for k in SIGNAL_KEYS},
            })
        # attach roll-up to the company record
        for k in SIGNAL_KEYS:
            rec[f"any_{k}"] = fa[f"any_{k}"]
        rec["founders_with_bio"] = fa["founders_with_bio"]
    return records, founder_rows
