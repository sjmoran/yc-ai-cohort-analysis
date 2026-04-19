# I Analyzed Every YC Company From Winter 2024 to Winter 2026. Here's What's Actually Changing.

**1,014 companies. Six cohorts. Five classification axes. A full reproducible pipeline. And a handful of findings that complicate the usual AI-startup narrative.**

---

If you follow YC's public company directory the way some of us watch the NFL draft, you already have a vibe: *"everything is AI now."* That is the right vibe, and also the least interesting thing you can say about it.

The more useful question is: AI *what*, exactly? Horizontal or vertical? Infra or application? Agents or copilots? Does "agent" mean something different in Winter 2026 than it did in Winter 2024, or is everyone just saying "agent" when they used to say "copilot"? Is YC rewarding workflow automation over foundation models now, or is it the other way around? And does it matter *who* founds these companies?

I wrote a small pipeline that ingests every company from the last six YC cohorts — Winter 2024, Winter 2025, Spring 2025, Summer 2025, Fall 2025, Winter 2026 — classifies each AI company on five axes (end market × product layer × AI pattern × buyer × wedge archetype) plus ~25 binary signals, then computes cohort-level trends, language drift, and founder-background correlations.

**The whole thing is open source and reproducible.** You can see the [classification rules](yc_ai_analysis/config/taxonomy.yaml), re-run `python main.py`, or swap in a different cohort. Every label carries the keywords that fired it, so every claim in this article is auditable.

This post is the readable version. Let's go.

---

## TL;DR — seven shifts

1. **AI is no longer a category at YC. It is the default.** 86% of Winter 2024 was AI. 93% of Winter 2026 is. Non-AI companies are a rounding error.
2. **AI companies are verticalizing, fast.** Vertical positioning went from 59% → 71%. Horizontal went from 15% → 9%. "AI for anything" is dying.
3. **The RAG era ended quietly.** `rag` mentions fell -7.8pp. `retrieval` -6.3pp. `fine-tuning` -2.9pp. Nobody held a funeral.
4. **Agents are real — but partly rhetorical.** The term `agent` grew +16.2pp. The classifier-visible autonomous-agent pattern grew +11.8pp. ~4pp of the agent boom is re-labeled copilots.
5. **AI-native services are emerging as a real GTM wedge**, not just a Twitter meme. Law firms, accounting firms, brokerages — run by agents, sold as software.
6. **Compliance and audit are having a moment.** `audit` +7.9pp, `EU AI Act / regulation` +6.2pp. Compliance-heavy wedges are quietly winning in regulated verticals.
7. **Robotics is louder than anyone is giving it credit for.** Robotics / Embodied AI grew +9.4pp. Drones, humanoid, industrial — all rising.

![AI share of each YC cohort, with total cohort size](charts/ai_share_over_time.png)

---

## How the pipeline works, in 60 seconds

- Cohort lists come from [`yc-oss/api`](https://github.com/yc-oss/api), a public mirror of YC's Algolia index. That gave me `name`, `one_liner`, `long_description`, `tags`, `industry`, etc., for every company in each batch.
- For each company, I pulled its YC company page and extracted the Inertia.js `data-page` attribute — a JSON blob embedded in every page that contains founders, launch posts, and primary partner. That's how I got founder bios without scraping LinkedIn.
- Classification is deterministic rule-based matching: for each axis, the matcher with the most keyword hits wins (ties broken by declaration order). No black-box model. Everything is a YAML file.
- Every label is audited: the `*_hits` columns in `classified_ai_companies.csv` show which keywords fired.

Total wall-clock time: ~20 seconds on a cached run. Source at the bottom.

---

## Finding 1: AI is no longer a category, it's a prerequisite

| Cohort | Total | AI-focused | AI share |
|---|---|---|---|
| Winter 2024 | 251 | 215 | 86% |
| Winter 2025 | 167 | 151 | 90% |
| Spring 2025 | 145 | 134 | 92% |
| Summer 2025 | 168 | 157 | 94% |
| Fall 2025 | 151 | 144 | 95% |
| Winter 2026 | 132 | 123 | 93% |

I set the AI-detection bar reasonably high — a company needs either an explicit AI tag, a strong AI phrase in its description, or two weaker AI phrases. This isn't "mentions ML once"; this is "the product is AI-first."

93% isn't a fluke, and it isn't noise. It's a change in what "a YC company" means. Writing about the AI share of a YC batch is like writing about the JavaScript share of a frontend codebase. The interesting questions have moved on.

---

## Finding 2: AI companies are verticalizing, and fast

Six cohorts ago, a clear majority of AI startups were positioned as cross-industry. Today, a clear majority are positioned as the AI answer to *a specific operational process in a specific industry*.

- **Vertically-positioned AI companies**: 59% → 71% (+11.7pp)
- **Horizontally-positioned**: 15% → 9% (-6pp)

![Vertical vs horizontal positioning of AI companies per cohort](charts/vertical_vs_horizontal.png)

The biggest absorbers of attention in the recent cohorts:

- **Financial Services / Fintech**: +6.1pp (16% → 22%). Specifically: AP/AR automation, internal audit, FP&A, brokerage. *FullSeam — "AI employee for finance and accounting teams" (W26). Oxus — "AI-powered automation for internal audit workflows" (W26). Panta — "Commercial insurance brokerage run by AI agents. Scales like software" (W26).*
- **Manufacturing / Industrial**: +5.0pp. Squid ("AI-powered grid planning"), Servo7 ("Industry Robots - Ready to Work"), OctaPulse ("Robotics and computer vision to automate fish farming").
- **Legal**: +3.4pp (2% → 6%). LegalOS ("AI-powered law firm for complex work visas"), General Legal ("The AI native law firm for growth stage companies"), Arcline ("Startup legal work handled by elite lawyers & same-day turnaround"), Stilta ("Cursor for patent practitioners").

At the other end of the table, **Developer Tools fell -8.4pp**. This surprised me. My prior was that "AI for developers" was still mid-peak. It isn't; the AI-for-devs wedge looks saturated. DevEx is still enormous by raw volume (105 companies across the six cohorts), but it's losing cohort share to industry-specific wedges that are easier to differentiate in a market where every team has a copilot.

![End-market rank changes across cohorts](charts/bump_end_market.png)

Takeaway: if you're pitching a horizontal AI product to YC in 2026 and your pitch doesn't end with "…starting with $industry," you're swimming upstream.

---

## Finding 3: The RAG era ended quietly

This was the most surprising finding to me. Remember 2023-2024? Every second AI startup was "chat with your data," built a vector DB wrapper, or shipped a RAG framework. Check the current trajectory:

| Term | Winter 2024 → Winter 2026 |
|---|---|
| `rag` | 40% → 32% (-7.8pp) |
| `retrieval` | 40% → 34% (-6.3pp) |
| `fine-tuning` | 4% → 1% (-2.9pp) |
| `knowledge` (base/graph) | 5% → 2% (-2.7pp) |
| `copilot` | 10% → 5% (-5.4pp) |
| `reasoning` | 3% → 2% (-1.6pp) |

RAG isn't dead — it's plumbing now. It's not something a YC pitch wastes word count on any more. Same with fine-tuning: you don't announce it, because if you need it you do it and move on.

What replaced RAG-as-pitch is not RAG-as-pitch-v2. It's **infrastructure for agents**:

| Term | Rise |
|---|---|
| `infrastructure` | +16.6pp |
| `agent` | +16.2pp |
| `autonomous` | +10.9pp |
| `security` | +8.5pp |
| `audit` | +7.9pp |
| `workflow` | +7.0pp |
| `voice` | +6.6pp |
| `EU AI Act / regulation` | +6.2pp |
| `enterprise` | +5.7pp |
| `end-to-end` | +5.1pp |

![Buzzword usage share across cohorts](charts/term_trends.png)

If you're trying to read the market, don't read a 2024 post about RAG pipelines. Read what the last four months of YC-backed infra companies ship.

---

## Finding 4: Agents are real — but partly rhetorical

"Agent" grew faster than any other single term across the six cohorts: +16.2pp. That's a headline. But here's the interesting move: I can compare the language shift to the classifier's *structural* category for autonomous-agent companies.

- **Term `agent` share** in descriptions: +16.2pp
- **Autonomous-Agent classifier pattern** share: +11.8pp
- **Gap**: ~4.4pp

The classifier pattern fires on things like "ai sdr," "ai analyst," "end-to-end autonomous," "digital worker," "ai employee," "agents that…" — the structural signals of a company whose product *is* an agent, not just a company that uses the word.

So: roughly 73% of the agent rise is real (the classifier agrees), and ~27% is re-labeling. Simultaneously, `copilot` fell -5.4pp. My read: a non-trivial chunk of what would have shipped as "copilot for X" in late 2024 ships as "AI agent for X" in late 2025. Same product, better marketing.

![AI-pattern composition across cohorts](charts/stacked_area_ai_pattern.png)

Concrete examples of companies whose product *is* genuinely an agent, not just a rename:

- Corvera — "Fully autonomous operations for CPG brands" (W26)
- Panta — "Commercial insurance brokerage run by AI agents. Scales like software." (W26)
- Hex Security — "Agentic Offensive Security at Scale" (W26)
- FullSeam — "AI employee for finance and accounting teams" (W26)
- Lance — "AI Agent Built for Hotel Operations" (W26)

The word means something different now. It used to mean "an LLM that calls tools." It now more often means "a product sold as a full-time headcount replacement, billed as software."

---

## Finding 5: The AI-native service firm is becoming a real wedge

In the wedge axis, the two fastest-rising archetypes both imply selling *labor*, not software:

- **Replaces outsourced labor / BPO**: +3.5pp (~8% → ~11%)
- **AI-native service replacement**: stable but increasingly concrete

A year ago, "AI law firm" was a shitpost on Twitter. Now:

- LegalOS — "AI-powered law firm for complex work visas" (W26)
- General Legal — "The AI native law firm for growth stage companies" (W26)
- Panta — "Commercial insurance brokerage run by AI agents" (W26)
- FullSeam — "AI employee for finance and accounting teams" (W26)

These aren't SaaS sold to law firms. These *are* law firms. The pricing is per-matter or per-FTE-replaced, not per-seat-per-month. That is a meaningfully different business shape: the TAM is the labor bill, not the software budget. It's also a wedge that benefits from every tick of agent reliability — because reliability is what lets them stop requiring human-in-the-loop review on every output.

This is the wedge I'm watching hardest. If agent reliability keeps improving on the trajectory of the last 12 months, "AI-native firm that replaces $industry" is going to produce a disproportionate share of the large outcomes from these cohorts.

---

## Finding 6: Compliance and audit are quietly winning

I didn't expect this one. Compliance has been a persistent backdrop in enterprise AI sales, but it showed up in the data more clearly than I anticipated:

- **Compliance-heavy wedge**: +3.1pp
- `audit` term: +7.9pp
- `EU AI Act / regulation` term: +6.2pp
- `security`: +8.5pp

Concrete recent examples:

- Ritivel — "AI-native platform for regulatory document submission" (W26)
- Oxus — "AI-powered automation for internal audit workflows" (W26)
- Velum Labs — "Firewall that controls access to information across AI and humans" (W26)
- MouseCat — "The AI Toolkit for Risk Teams" (W26)
- Veriad — "AI compliance officers" (W26)

Two things are happening simultaneously. First, regulated industries (healthcare, fintech, legal, defense) are where the vertical wedges are growing fastest — so the audit-trail requirements come with the territory. Second, there's a class of companies being founded specifically to *sell* compliance/audit/governance primitives to everyone else — Velum, MouseCat, Oxus. Evaluation/observability for AI, pitched as governance, is the same play from a different angle.

![Signal-share trends: agent / workflow / compliance / voice / labor-replacement](charts/signal_trends.png)

If you're founding a company into a regulated space, the 2024-era move was "we'll deal with compliance at the enterprise-contract stage." The 2026-era move is leading with it.

---

## Finding 7: Robotics is underrated in the coverage

Robotics / Embodied AI grew **+9.4pp** across the six cohorts (6% → 15%). That's the second-biggest mover in the AI-pattern axis, behind Autonomous Agent. And you don't hear about it on the AI-Twitter podcast circuit because the incumbents (Figure, 1X, Physical Intelligence) suck up all the oxygen.

Recent examples that aren't any of those:

- Servo7 — "Industry Robots - Ready to Work" (W26)
- OctaPulse — "Robotics and computer vision to automate fish farming from hatchery" (W26)
- GrazeMate — "Robot Cowboys that Herd Cattle with AI Drones" (W26)
- Polymath — "Long-horizon RL" (W26)
- Hlabs — "Making an industrial supply chain for building robots in the USA" (W26)
- Human Archive — "Multimodal data provider for robotics learning" (W26)

Notice the shape: these aren't trying to be general-purpose humanoid companies. They're going vertical *inside* robotics, same as everyone else is going vertical inside software. Same wedge pattern, different medium.

---

## Founder backgrounds: what actually correlates with what

I pulled founder bios out of every YC company page and tagged each bio for seven background signals: ex-big-tech, ML research, GTM/operator, domain expert, repeat founder, enterprise-sales background, regulated-industry background.

Then I crossed them with product layer. The results were not uniform:

![Founder-background share (%) by product layer](charts/founder_vs_product_layer.png)

The cleanest signals:

- **Services-with-Software startups** over-index hard on ex-big-tech and enterprise backgrounds (57% / 36%). These are the people who know what a Fortune 500 procurement cycle feels like, which is the unfair advantage for anyone trying to sell a managed AI service to that buyer.
- **Data Layer / Evaluation / Observability** skew technical — research-ML + big-tech engineering backgrounds. Also checks out: these products are bought by developers, and their founders are developers.
- **Vertical Model / Domain Model** over-indexes on domain experts. The dataset you need to train a specialized model sits behind a domain wall, and hiring your way over the wall is slow.
- **Agent Platform** has the highest repeat-founder density of any layer (50%). My read: horizontal agent platforms require distribution and trust to sell, both of which second-time founders accumulate. It's also the layer most likely to get eaten by an incumbent, which is a reason you'd want someone who has navigated that before.

The thing I was *hoping* to see — operator/GTM backgrounds clustering around Workflow Automation and Services-with-Software — is only weakly there (4% / 0%). Bios systematically under-represent GTM experience because founders write bios to look technical. Treat that row as noisy.

---

## What to build, concretely

Five startup archetypes where the data makes the strongest case:

1. **AI-native service firm replacing an outsourced team.** Accounting, SDR, paralegal, hotel ops, dispatch, claims adjuster, compliance reviewer. Price per FTE-equivalent. Lean on reliability metrics. Single-digit percentage of the labor spend they're replacing.
2. **Vertical workflow automation inside a regulated industry.** Prior-auth in healthcare. KYC/AML in fintech. Disclosure review in legal. Audit docs in compliance. Buyers already have the budget line; you show up and absorb it.
3. **Agent-era infrastructure.** Eval, observability, orchestration, guardrails, voice plumbing. The plumbing shifted from RAG to agents. If you're technical and you can pick one narrow layer and nail it, the enterprise-buyer version of this is wide open.
4. **Voice AI for a specific industry**, not a general voicebot. Healthcare scribes, home-service dispatch, veterinary intake, patient outreach. `voice` mentions rose +6.6pp and the winners are all vertical.
5. **Vertical robotics for an unsexy industry.** Fish farming, cattle herding, fabrication, grid planning, warehousing. Forget the humanoid race; find an industry where robots save an hour per worker per day.

The anti-patterns are just as clear:

- "AI for everyone" horizontal positioning.
- Anything whose top descriptor is RAG, retrieval, fine-tuning, or "chat with your data."
- Copilot-for-X with no expansion to a full autonomous version.
- Dev-tools-generally without a specific, expensive workflow you're eating.

---

## Caveats

Let me be explicit about what this analysis cannot do.

- Keyword matching will over-fire on ambiguous terms. A real-estate company mentioning "agent" will sometimes get tagged as autonomous-agent. A fintech mentioning "compliance officer" might leak into Legal. The `*_hits` audit columns in the output CSVs let you find and fix these; a handful of specific examples in this article are the ones where the label and the actual business clearly align.
- Six cohorts is a short time series. Single pp-delta numbers are noisy; trust the full trajectories in the charts more than individual deltas. The stacked-area + bump-chart pair is the right way to look at each axis.
- Founder-bio text is often boilerplate or blank. The background signals are directional, not precise. In particular, GTM-experience detection is weak because founders don't write "I sold ads at Google" in their bio even when they did.
- "AI company" is itself contested. 93% AI share reflects how deeply AI vocabulary has penetrated the YC application pool, not a hard technical claim about whether every one of these companies trains its own model.
- This analysis is a snapshot of YC — a very specific founder ecosystem that is not representative of all AI startups. Interpret findings as "here is what one very influential accelerator is funding," not "here is what AI is."

---

## The one-sentence take

The YC AI ecosystem is quietly migrating from "here is a better LLM tool" to "here is a company that does a specific industry's work for them," and the language, founder patterns, and wedge choices are all moving in the same direction simultaneously. If you want to build something that matches the direction the cohorts are drifting, verticalize, sell labor-equivalent pricing into a regulated industry, and lead with audit-readiness rather than speed.

---

## Source and reproducibility

The whole pipeline — scraper, classifier, taxonomy YAML, charts, narrative — is [open source](yc_ai_analysis/). To re-run on future cohorts, add a line to `config/cohorts.yaml` and run `python main.py`. Every chart in this post was generated by that pipeline; every number I cite lives in a CSV under `outputs/tables/`.

If you find a classification that looks wrong, the fix is a one-line YAML edit. That was the point of building it this way.

---

*Dataset: 1,014 YC companies, Winter 2024 through Winter 2026. Analysis built in Python with httpx, pandas, matplotlib. Classification taxonomy is inspectable at `config/taxonomy.yaml`. Full narrative with tables in `outputs/analysis_summary.md`; one-page bullet version in `outputs/key_findings.md`.*
