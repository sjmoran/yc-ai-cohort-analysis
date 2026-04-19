# YC AI Cohort Analysis

**An open, reproducible pipeline that analyzes every Y Combinator company from the last six cohorts (Winter 2024 → Winter 2026) and extracts trends in how AI startup positioning, product patterns, and YC's taste are shifting over time.**

> 1,014 companies. Six cohorts. A deterministic, inspectable classifier. Every number in every chart is traceable back to a row in a CSV and every label to a keyword match.

📖 **Companion Medium article:** [*I Analyzed Every YC Company From Winter 2024 to Winter 2026. Here's What's Actually Changing*](https://medium.com/@sean.j.moran/i-analyzed-every-yc-company-from-winter-2024-to-winter-2026-heres-what-s-actually-changing-2e9d9d40d0da)

> **If this dataset, the charts, or the analysis inform your own writing, research, or talks, please cite the Medium article.** That's the primary source of record for this work; the repository is the reproducibility backing.

---

## Headline findings

1. **AI is no longer a category at YC — it's the default.** 86% of Winter 2024 was AI-focused; 93% of Winter 2026 is.
2. **AI companies are verticalizing fast.** Vertical positioning 59% → 71%; horizontal 15% → 9%. Biggest absorbers: Fintech (+6.1pp), Manufacturing (+5.0pp), Legal (+3.4pp).
3. **The RAG era ended quietly.** `rag` -7.8pp, `retrieval` -6.3pp, `fine-tuning` -2.9pp, `copilot` -5.4pp.
4. **Agents are real — but partly rhetorical.** Term `agent` rose +16.2pp; the classifier's Autonomous Agent pattern rose +11.8pp. The 4.4pp gap is mostly re-labeled copilots.
5. **AI-native service firms are emerging as a real wedge.** Replaces-outsourced-labor / BPO archetype +3.5pp; concrete examples across accounting, legal, brokerage, hotel ops.
6. **Compliance and audit are quietly central.** `audit` +7.9pp, `EU AI Act / regulation` +6.2pp, compliance-heavy wedge +3.1pp.
7. **Robotics is underrated in the discourse.** Robotics / Embodied AI +9.4pp (6% → 15%). Vertical robotics plays across fish farming, cattle herding, fabrication, logistics.

Full narrative with tables and company examples: [`outputs/analysis_summary.md`](outputs/analysis_summary.md).
One-page bullet summary: [`outputs/key_findings.md`](outputs/key_findings.md).
Medium-ready long-form article: [`outputs/MEDIUM_ARTICLE.md`](outputs/MEDIUM_ARTICLE.md).

---

## Selected figures

All 16 are in [`outputs/charts/`](outputs/charts/). Highlights:

| | |
|---|---|
| ![AI share over time](outputs/charts/ai_share_over_time.png) | ![Vertical vs horizontal](outputs/charts/vertical_vs_horizontal.png) |
| **AI share of each cohort** (86% → 93%) | **Vertical vs horizontal** (59% → 71%) |
| ![Term trends](outputs/charts/term_trends.png) | ![End-market rank changes](outputs/charts/bump_end_market.png) |
| **Buzzword usage per cohort** — RAG down, agent/infra/audit up | **End-market rank changes** — Fintech, Manufacturing, Legal rising |

Also available: stacked-area per axis (`stacked_area_*.png`), bump charts per axis (`bump_*.png`), an end-market × AI-pattern heatmap (`heatmap_end_market_x_ai_pattern.png`), buyer/wedge/product-layer trajectories, a founder-background × product-layer matrix, and an overall signals-over-time chart.

---

## Quick start

### Option 1: reproduce from cached data (~20 seconds)

The repo ships with the merged processed dataset (`data/processed/raw_companies.json`, 9 MB), so you can regenerate every table, chart, and the narrative without hitting the network.

```bash
git clone https://github.com/sjmoran/yc-ai-cohort-analysis.git
cd yc-ai-cohort-analysis
pip install -r requirements.txt
python main.py --skip-scrape
```

Outputs appear under `outputs/`:

```
outputs/
├── charts/               # 16 PNGs
├── tables/               # 25 CSVs
├── analysis_summary.md   # full narrative with tables + examples
├── key_findings.md       # one-page bullet summary
└── MEDIUM_ARTICLE.md     # long-form article
```

### Option 2: fresh scrape (~30 seconds)

```bash
python main.py --no-cache
```

This hits the yc-oss Algolia mirror for batch lists and then fetches every YC company page (~1,000 pages, 20-way async) to extract founder bios and launch posts. Network caches go into `data/raw/` (not committed; regenerable).

---

## How it works

### Data sources

- **Cohort lists** come from [`yc-oss/api`](https://github.com/yc-oss/api) — a daily-refreshed public mirror of YC's Algolia index. Stable, structured JSON with all the basic company metadata.
- **Founder bios, launch posts, and primary partner** come from YC's own public company pages (`https://www.ycombinator.com/companies/<slug>`). Each page embeds its full state as Inertia.js `data-page="<html-escaped-json>"`, which we parse.

Both sources are public. No scraping of private data, no authenticated endpoints, no LinkedIn.

### Classification approach

Every classification axis is defined in [`config/taxonomy.yaml`](config/taxonomy.yaml) as an ordered list of labeled matchers with keyword lists. For each company, the classifier:

1. Assembles a lowercased text blob from `name + tagline + long_description + launch_post_text + tags + industries`.
2. For each axis, counts keyword hits per matcher; the matcher with the most hits wins, ties broken by declaration order. This "best-evidence-wins" scoring is what stops e.g. a 6-healthcare-hit fintech getting coded as fintech because `payments` came up in the launch post.
3. Binary signals (`mentions_agents`, `regulated_industry`, etc.) are simple boolean "any keyword hit."
4. AI-detection requires either (a) one strong AI tag, (b) one strong AI phrase, or (c) ≥2 weaker AI phrases.
5. Wedge has a post-classification fallback: if no wedge keyword fired, the classifier infers from `labor_replacement_angle`, `services_angle`, `developer_tooling_angle`, or `mentions_compliance`. This fills in the non-explicit majority without over-labeling.

**Every label is auditable.** The `*_hits` columns in `outputs/tables/classified_ai_companies.csv` show which keywords fired. If a classification looks wrong, find the row, inspect the hits, edit the YAML, and re-run.

---

## Project layout

```
yc_ai_analysis/
├── config/
│   ├── cohorts.yaml          # which batches to include
│   ├── taxonomy.yaml         # end market × product layer × AI pattern × buyer × wedge
│   └── keywords.yaml         # AI detection + buzzwords + founder-signal phrases
├── src/
│   ├── scrape_yc.py          # batch list (yc-oss API) + per-company scrape (Inertia data-page)
│   ├── classify_ai.py        # AI detection + multi-axis classifier (hit-count scoring)
│   ├── founder_analysis.py   # per-founder bio signals + per-company rollups
│   ├── trend_analysis.py     # cohort metrics, deltas, momentum, emerging, term frequency
│   ├── visualize.py          # all chart generation
│   └── report.py             # writes analysis_summary.md and key_findings.md
├── data/
│   ├── raw/                  # (gitignored) per-company HTML cache
│   └── processed/
│       └── raw_companies.json  # merged scrape output; committed for reproducibility
├── outputs/
│   ├── charts/               # 16 PNGs
│   ├── tables/               # 25 CSVs
│   ├── analysis_summary.md   # full narrative
│   ├── key_findings.md       # one-page summary
│   └── MEDIUM_ARTICLE.md     # long-form article
├── main.py                   # end-to-end orchestrator
├── requirements.txt
└── README.md
```

---

## What the tables contain

| File | Content |
|---|---|
| `classified_ai_companies.csv` | All companies, all labels, plus `*_hits` audit columns. |
| `ai_companies.csv` | AI-only subset of the above. |
| `raw_companies.csv` | Flat-file view of the scrape output. |
| `cohort_metrics.csv` | One row per cohort: totals, AI share, binary-signal shares. |
| `axis_shares_<axis>.csv` | Long format: `(cohort, label) → count, share`. |
| `deltas_<axis>.csv` | Per-label pp-delta (latest − earliest), growth ratio, slope momentum, per-cohort rank. |
| `trend_deltas.csv` | All axes concatenated. |
| `emerging_<axis>.csv`, `emerging.csv` | Labels where late-half share >> early-half share. |
| `term_frequencies.csv`, `term_frequencies_summary.csv` | Buzzword share per cohort + pp-delta. |
| `founder_signals.csv` | One row per founder with bio signal booleans. |
| `wedge_analysis.csv` | Per-company inferred initial wedge + likely expansion path. |

---

## What the charts contain

| File | Shows |
|---|---|
| `ai_share_over_time.png` | Cohort size + AI count as bars, AI share as line overlay. |
| `stacked_area_<axis>.png` | Share composition of each axis across cohorts. |
| `bump_<axis>.png` | Rank changes of top-N labels over time. |
| `heatmap_end_market_x_ai_pattern.png` | Where AI patterns concentrate by vertical. |
| `term_trends.png` | Buzzword share trajectories per cohort. |
| `vertical_vs_horizontal.png` | Vertical vs horizontal positioning shift. |
| `signal_trends.png` | agent / workflow / compliance / voice / on-prem / replaces-role shares. |
| `founder_vs_product_layer.png` | Founder-background composition by product layer. |

---

## Tuning the analysis

Everything is YAML. To change how the classifier thinks, edit a config file and re-run.

### Add or tighten a category

In `config/taxonomy.yaml`, each axis is an ordered list of matchers:

```yaml
end_market:
  - label: "Healthcare / Biotech"
    any_of: ["healthcare", "clinic", "hospital", "medical ", ...]
  - label: "Legal"
    any_of: ["law firm", "lawyer", "paralegal", ...]
```

To **add a new end market**, append a new matcher with a specific keyword list.
To **stop over-firing** on a category, delete the noisy keyword, re-run, and inspect `classified_ai_companies.csv::<axis>_hits` to verify the fix.

### Track a new buzzword

Append to `config/keywords.yaml::buzzwords`:

```yaml
buzzwords:
  "my-new-term": ["substring1", "substring2"]
```

Re-run. It'll show up in `outputs/tables/term_frequencies*.csv` and the term-trend chart.

### Extend to future cohorts

Add a new block to `config/cohorts.yaml`:

```yaml
cohorts:
  - name: "Spring 2026"
    slug: "spring-2026"
    order: 6
```

Then `python main.py` (no flags) — the scraper will pull the new batch and everything downstream updates automatically.

---

## Methodology in one page

1. **Collect.** For each cohort, pull the yc-oss JSON list. For each company, fetch its YC company page and extract the Inertia `data-page` JSON for founders, launches, and partner.
2. **Filter AI.** A company is AI-focused if it has a strong AI tag, a strong AI phrase in its text, or ≥2 weaker AI indicators.
3. **Classify.** For each AI company, label five axes via hit-count-wins scoring over keyword matchers defined in YAML.
4. **Extract signals.** ~25 binary signals (mentions_agents, regulated_industry, etc.), plus founder background flags from bio text.
5. **Compute trends.** Cohort-level shares, pp-deltas, growth ratios, linear-slope momentum, per-cohort ranks, emerging categories, term frequency drift.
6. **Infer wedge.** Per-company regex-based inference of initial wedge + likely expansion path.
7. **Render.** 16 charts plus two markdown reports.

---

## Limitations

- **Keyword matching will over-fire on ambiguous terms** (e.g., a real-estate company mentioning "agent"). The audit columns make it visible; the fix is a YAML edit.
- **Six cohorts is a short time series.** Trust the full trajectories in the charts more than single pp-delta numbers.
- **Founder bios are uneven.** Many are short, promotional, or missing; GTM-background detection in particular is under-counted because founders write bios to look technical.
- **"AI company" is contested.** The 93% AI share reflects how deeply AI vocabulary has penetrated the YC application pool, not a technical claim that every one of these trains its own model.
- **YC ≠ all of AI.** This is a snapshot of one very influential accelerator, not the whole ecosystem.

---

## Requirements

```
httpx>=0.27
pandas>=2.0
pyyaml>=6.0
matplotlib>=3.7
tabulate>=0.9
```

Python 3.10+. Total install: ~30 MB.

---

## License

MIT. If you use the dataset or charts, a link back is appreciated but not required.

## Citation

If this analysis informs a piece of writing, research, or a talk, please cite the Medium article as the primary source:

> Moran, S. (2026). *I Analyzed Every YC Company From Winter 2024 to Winter 2026. Here's What's Actually Changing.* Medium. https://medium.com/@sean.j.moran/i-analyzed-every-yc-company-from-winter-2024-to-winter-2026-heres-what-s-actually-changing-2e9d9d40d0da

BibTeX:

```bibtex
@misc{moran2026ycai,
  author       = {Moran, Sean},
  title        = {I Analyzed Every YC Company From Winter 2024 to Winter 2026. Here's What's Actually Changing.},
  year         = {2026},
  howpublished = {Medium},
  url          = {https://medium.com/@sean.j.moran/i-analyzed-every-yc-company-from-winter-2024-to-winter-2026-heres-what-s-actually-changing-2e9d9d40d0da},
  note         = {Code and data: \url{https://github.com/sjmoran/yc-ai-cohort-analysis}}
}
```
