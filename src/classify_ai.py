"""
Rule-based, inspectable AI classifier.

Produces, per company:
  * is_ai              (bool, with the reason(s) that fired)
  * end_market         (best label from taxonomy.end_market)
  * product_layer      (best label from taxonomy.product_layer)
  * ai_pattern         (best label from taxonomy.ai_pattern)
  * buyer              (best label from taxonomy.buyer)
  * wedge              (best label from taxonomy.wedge)
  * binary signals     (mentions_agents, mentions_workflow, etc.)
  * appears_vertical   (heuristic: matched a specific vertical end_market)
  * appears_horizontal (heuristic: explicitly horizontal OR didn't match any vertical)
  * services_angle     (heuristic signal for services-with-software wedge)
  * labor_replacement_angle
  * developer_tooling_angle
  * regulated_industry

This module is deterministic and uses only substring matching on the company's
combined text (name + tagline + description + launch body + tags). It is
designed to be inspectable: every classification carries the matched keywords
so downstream consumers can audit the labels.
"""
from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import yaml

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Text assembly
# --------------------------------------------------------------------------- #
def _assemble_text(rec: dict) -> str:
    parts: list[str] = []
    for key in ("company_name", "tagline", "full_description", "launch_post_text"):
        v = rec.get(key)
        if v:
            parts.append(str(v))
    tags = rec.get("tags") or []
    parts.append(" ".join(tags))
    industries = rec.get("industries") or []
    parts.append(" ".join(industries))
    return " | ".join(parts).lower()


def _match_any(text: str, needles: list[str]) -> list[str]:
    hits = []
    for n in needles:
        n_low = n.lower()
        if n_low in text:
            hits.append(n_low)
    return hits


# --------------------------------------------------------------------------- #
# AI detection
# --------------------------------------------------------------------------- #
def detect_ai(rec: dict, keywords: dict) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    tags_all = [
        *(rec.get("tags") or []),
        *(rec.get("tags_highlighted") or []),
        *(rec.get("tags_detail") or []),
        rec.get("industry") or "",
        rec.get("subindustry") or "",
        *(rec.get("industries") or []),
    ]
    tags_lower = {t.lower() for t in tags_all if t}
    for t in keywords["ai_detection"]["strong_tags"]:
        if t.lower() in tags_lower:
            reasons.append(f"tag:{t}")
    text = _assemble_text(rec)
    strong_hits = _match_any(text, keywords["ai_detection"]["strong_phrases"])
    for s in strong_hits:
        reasons.append(f"strong:{s.strip()}")
    weak_hits = _match_any(text, keywords["ai_detection"]["weak_phrases"])
    if len(weak_hits) >= 2 and not reasons:
        reasons.extend(f"weak:{w}" for w in weak_hits[:3])
    return bool(reasons), reasons


# --------------------------------------------------------------------------- #
# Multi-axis classification
# --------------------------------------------------------------------------- #
def _classify_axis(text: str, matchers: list[dict]) -> tuple[str | None, list[str]]:
    """Return (label, hits) for the best-scoring matcher. Score = number of
    distinct keyword hits; ties broken by matcher declaration order. This
    handles companies that mention multiple industries/patterns by giving
    the label with the strongest evidence."""
    best_label: str | None = None
    best_hits: list[str] = []
    best_score = 0
    for m in matchers:
        any_hits = _match_any(text, m.get("any_of", []))
        if not any_hits:
            continue
        all_of = m.get("all_of") or []
        if all_of and not all(a.lower() in text for a in all_of):
            continue
        score = len(any_hits)
        if score > best_score:
            best_score = score
            best_label = m["label"]
            best_hits = any_hits
    return best_label, best_hits


def classify_company(
    rec: dict, taxonomy: dict, keywords: dict
) -> dict[str, Any]:
    text = _assemble_text(rec)
    is_ai, ai_reasons = detect_ai(rec, keywords)

    end_market, em_hits = _classify_axis(text, taxonomy["end_market"])
    product_layer, pl_hits = _classify_axis(text, taxonomy["product_layer"])
    ai_pattern, ap_hits = _classify_axis(text, taxonomy["ai_pattern"])
    buyer, by_hits = _classify_axis(text, taxonomy["buyer"])
    wedge, wg_hits = _classify_axis(text, taxonomy["wedge"])

    # Binary signals
    binaries: dict[str, bool] = {}
    for signal, needles in taxonomy["binary_signals"].items():
        binaries[signal] = bool(_match_any(text, needles))

    # Derived signals
    vertical_markets = {
        "Healthcare / Biotech", "Legal", "Financial Services / Fintech",
        "Security", "Education", "Manufacturing / Industrial",
        "Logistics / Supply Chain", "Real Estate / Construction",
        "Government / Public Sector", "HR / Recruiting", "Customer Support",
    }
    appears_vertical = end_market in vertical_markets
    appears_horizontal = (
        end_market == "Horizontal / Multi-industry"
        or end_market is None
        or "horizontal" in text
    )
    # if both are true, vertical wins (explicit mention beats horizontal default)
    if appears_vertical and appears_horizontal:
        appears_horizontal = False

    services_angle = bool(
        _match_any(
            text,
            ["done for you", "done-for-you", "managed service", "we handle",
             "fully managed", "white-glove", "ai-native firm", "ai-native agency",
             "ai-native service"],
        )
    )
    labor_replacement_angle = bool(
        _match_any(
            text,
            ["replaces", "replace ", "instead of hiring", "no need to hire",
             "ai sdr", "ai analyst", "ai recruiter", "ai accountant",
             "ai paralegal", "ai engineer", "ai researcher", "ai worker",
             "digital worker", "ai employee"],
        )
    )
    developer_tooling_angle = bool(
        _match_any(
            text,
            ["developer", "sdk", "api-first", "for engineers", "pull request",
             "code review", "ci/cd"],
        )
    )

    # Post-classification wedge fallbacks: if the keyword-driven classifier
    # didn't fire, use other signals we already computed. These are lower
    # confidence so they sit after the explicit matchers.
    if not wedge:
        if labor_replacement_angle:
            wedge = "Replaces outsourced labor / BPO"
        elif services_angle:
            wedge = "AI-native service replacement"
        elif developer_tooling_angle and (buyer == "Developer"):
            wedge = "API-first"
        elif binaries.get("mentions_compliance"):
            wedge = "Compliance-heavy wedge"
        else:
            wedge = "Other"

    return {
        "is_ai": is_ai,
        "ai_reasons": ai_reasons,
        "end_market": end_market or "Other",
        "end_market_hits": em_hits,
        "product_layer": product_layer or "Application",
        "product_layer_hits": pl_hits,
        "ai_pattern": ai_pattern or "Other",
        "ai_pattern_hits": ap_hits,
        "buyer": buyer or "Mid-market / SMB",
        "buyer_hits": by_hits,
        "wedge": wedge,
        "wedge_hits": wg_hits,
        **binaries,
        "appears_vertical": appears_vertical,
        "appears_horizontal": appears_horizontal,
        "services_angle": services_angle,
        "labor_replacement_angle": labor_replacement_angle,
        "developer_tooling_angle": developer_tooling_angle,
        "is_b2b": bool(
            _match_any(text, ["b2b", "enterprise", "business", "team",
                              "sales", "fortune", "smb", "mid-market"])
        ),
        "is_b2c": bool(
            _match_any(text, ["consumer", "b2c", "personal use", "individuals",
                              "everyday users", "dating", "fitness"])
        ),
    }


def classify_all(records: list[dict], taxonomy_path: Path, keywords_path: Path) -> list[dict]:
    taxonomy = yaml.safe_load(taxonomy_path.read_text())
    keywords = yaml.safe_load(keywords_path.read_text())
    out = []
    for rec in records:
        cls = classify_company(rec, taxonomy, keywords)
        out.append({**rec, **cls})
    return out
