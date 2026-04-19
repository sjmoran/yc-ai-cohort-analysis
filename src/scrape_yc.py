"""
YC batch + company scraper.

Two-pass design:
  1. Pull each target batch's company list from the yc-oss mirror of YC's
     Algolia index (fast, stable, well-structured JSON).
  2. For every company, fetch its YC company page and extract the Inertia.js
     `data-page` JSON blob, which contains founders, launches, partner, etc.

Raw responses are cached on disk so re-runs are cheap. All failures are logged
but never abort the run — missing records simply become null fields downstream.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from dataclasses import dataclass
from html import unescape
from pathlib import Path
from typing import Any

import httpx
import yaml

log = logging.getLogger(__name__)

YCO_BATCH_URL = "https://yc-oss.github.io/api/batches/{slug}.json"
YC_COMPANY_URL = "https://www.ycombinator.com/companies/{slug}"
USER_AGENT = "Mozilla/5.0 (research-analysis; yc-ai-analysis)"

# Inertia.js pages embed state as `data-page="<html-escaped-json>"`.
_DATA_PAGE_RE = re.compile(r'data-page="([^"]+)"')


@dataclass
class Cohort:
    name: str
    slug: str
    order: int
    baseline: bool = False


def load_cohorts(path: Path) -> list[Cohort]:
    data = yaml.safe_load(path.read_text())
    return [Cohort(**c) for c in data["cohorts"]]


# --------------------------------------------------------------------------- #
# Pass 1: batch list
# --------------------------------------------------------------------------- #
async def fetch_batch(
    client: httpx.AsyncClient, cohort: Cohort, cache_dir: Path
) -> list[dict]:
    cache = cache_dir / f"batch_{cohort.slug}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    url = YCO_BATCH_URL.format(slug=cohort.slug)
    r = await client.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()
    cache.write_text(json.dumps(data))
    log.info("batch %s: %d companies", cohort.slug, len(data))
    return data


# --------------------------------------------------------------------------- #
# Pass 2: per-company HTML scrape
# --------------------------------------------------------------------------- #
def _parse_company_page(html: str) -> dict[str, Any] | None:
    m = _DATA_PAGE_RE.search(html)
    if not m:
        return None
    try:
        page = json.loads(unescape(m.group(1)))
    except json.JSONDecodeError:
        return None
    props = page.get("props", {}) or {}
    company = props.get("company", {}) or {}
    founders = company.get("founders", []) or []
    launches = props.get("launches", []) or []

    # Trim founder fields to what we actually care about (avatar URLs are
    # huge and expire anyway).
    slim_founders = [
        {
            "full_name": f.get("full_name"),
            "title": f.get("title"),
            "founder_bio": f.get("founder_bio"),
            "linkedin_url": f.get("linkedin_url"),
            "twitter_url": f.get("twitter_url"),
            "is_active": f.get("is_active"),
        }
        for f in founders
    ]
    slim_launches = [
        {
            "title": l.get("title"),
            "tagline": l.get("tagline"),
            "body": l.get("body"),
            "created_at": l.get("created_at"),
            "vote_count": l.get("total_vote_count"),
        }
        for l in launches
    ]
    partner = company.get("primary_group_partner") or {}
    return {
        "founders": slim_founders,
        "launches": slim_launches,
        "partner_name": partner.get("full_name") if partner else None,
        "year_founded": company.get("year_founded"),
        "team_size_detail": company.get("team_size"),
        "location": company.get("location"),
        "city": company.get("city"),
        "country": company.get("country"),
        "linkedin_url": company.get("linkedin_url"),
        "twitter_url": company.get("twitter_url"),
        "github_url": company.get("github_url"),
        "tags_detail": company.get("tags"),
    }


async def fetch_company_page(
    client: httpx.AsyncClient, slug: str, cache_dir: Path
) -> dict[str, Any] | None:
    cache = cache_dir / f"company_{slug}.json"
    if cache.exists():
        return json.loads(cache.read_text())

    url = YC_COMPANY_URL.format(slug=slug)
    for attempt in range(3):
        try:
            r = await client.get(
                url, timeout=30, headers={"User-Agent": USER_AGENT}
            )
            if r.status_code == 404:
                log.warning("404 %s", slug)
                return None
            r.raise_for_status()
            parsed = _parse_company_page(r.text)
            if parsed is None:
                log.warning("no data-page for %s", slug)
                return None
            cache.write_text(json.dumps(parsed))
            return parsed
        except (httpx.HTTPError, httpx.TimeoutException) as e:
            log.warning("fetch %s attempt %d failed: %s", slug, attempt, e)
            await asyncio.sleep(2 ** attempt)
    return None


# --------------------------------------------------------------------------- #
# Orchestrator
# --------------------------------------------------------------------------- #
async def _run(cohorts: list[Cohort], cache_dir: Path, concurrency: int = 20):
    cache_dir.mkdir(parents=True, exist_ok=True)
    async with httpx.AsyncClient(follow_redirects=True) as client:
        # Pass 1
        batch_lists: dict[str, list[dict]] = {}
        for c in cohorts:
            batch_lists[c.slug] = await fetch_batch(client, c, cache_dir)

        # Pass 2
        sem = asyncio.Semaphore(concurrency)
        all_slugs: list[tuple[Cohort, dict]] = []
        for c in cohorts:
            for rec in batch_lists[c.slug]:
                all_slugs.append((c, rec))

        async def _one(idx: int, cohort: Cohort, rec: dict):
            slug = rec["slug"]
            async with sem:
                detail = await fetch_company_page(client, slug, cache_dir)
            if idx % 50 == 0:
                log.info("progress: %d / %d", idx, len(all_slugs))
            return cohort, rec, detail

        results = await asyncio.gather(
            *[_one(i, c, r) for i, (c, r) in enumerate(all_slugs)]
        )

    return results


def scrape_all(cohort_path: Path, cache_dir: Path) -> list[dict]:
    """Synchronous entrypoint. Returns merged list of company dicts."""
    cohorts = load_cohorts(cohort_path)
    log.info("scraping %d cohorts", len(cohorts))
    results = asyncio.run(_run(cohorts, cache_dir))

    merged: list[dict] = []
    for cohort, rec, detail in results:
        combined = {
            "company_name": rec.get("name"),
            "slug": rec.get("slug"),
            "yc_batch": cohort.name,
            "cohort_order": cohort.order,
            "company_url": rec.get("url"),
            "website": rec.get("website"),
            "tagline": rec.get("one_liner"),
            "full_description": rec.get("long_description"),
            "tags": rec.get("tags", []),
            "tags_highlighted": rec.get("tags_highlighted", []),
            "industry": rec.get("industry"),
            "subindustry": rec.get("subindustry"),
            "industries": rec.get("industries", []),
            "regions": rec.get("regions", []),
            "location_raw": rec.get("all_locations"),
            "team_size": rec.get("team_size"),
            "stage": rec.get("stage"),
            "status": rec.get("status"),
            "isHiring": rec.get("isHiring"),
            "top_company": rec.get("top_company"),
            "nonprofit": rec.get("nonprofit"),
            "launched_at": rec.get("launched_at"),
        }
        if detail:
            combined.update(
                year_founded=detail.get("year_founded"),
                location=detail.get("location"),
                city=detail.get("city"),
                country=detail.get("country"),
                partner_name=detail.get("partner_name"),
                linkedin_url=detail.get("linkedin_url"),
                twitter_url=detail.get("twitter_url"),
                github_url=detail.get("github_url"),
                founders=detail.get("founders") or [],
                launches=detail.get("launches") or [],
                tags_detail=detail.get("tags_detail"),
            )
        else:
            combined.update(founders=[], launches=[])
        combined["founder_count"] = len(combined.get("founders") or [])
        # Primary launch text for downstream classifiers
        launches = combined.get("launches") or []
        combined["launch_post_text"] = (
            launches[0].get("body") if launches else None
        )
        merged.append(combined)
    return merged


def main():
    import argparse

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/cohorts.yaml")
    ap.add_argument("--cache", default="data/raw")
    ap.add_argument("--out", default="data/processed/raw_companies.json")
    args = ap.parse_args()

    start = time.time()
    records = scrape_all(Path(args.config), Path(args.cache))
    log.info("scraped %d companies in %.1fs", len(records), time.time() - start)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(records, indent=2))
    log.info("wrote %s", out)


if __name__ == "__main__":
    main()
