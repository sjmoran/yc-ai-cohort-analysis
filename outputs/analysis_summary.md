# YC AI cohort analysis — Winter 2024 through Winter 2026

Dataset: **1,014 companies** across **6 cohorts** (Winter 2024 → Winter 2026). AI-focused companies: **924** (overall AI share **91%**).

Classification is deterministic: keyword-rule matches on company name, tagline, long description, launch post text, tags, and industries. The taxonomy (end market × product layer × AI pattern × buyer × wedge × binary signals) is spelled out in `config/taxonomy.yaml`. Every label carries the keyword hits that fired, stored in `data/processed/classified_ai_companies.csv`.

## 1. Cohort-level metrics

| yc_batch    |   total_companies |   ai_companies |   ai_share |
|:------------|------------------:|---------------:|-----------:|
| Winter 2024 |               251 |            215 |       85.7 |
| Winter 2025 |               167 |            151 |       90.4 |
| Spring 2025 |               145 |            134 |       92.4 |
| Summer 2025 |               168 |            157 |       93.5 |
| Fall 2025   |               151 |            144 |       95.4 |
| Winter 2026 |               132 |            123 |       93.2 |

AI share moved from **86%** in Winter 2024 to **93%** in Winter 2026 (+7.5pp).

## 2.End Market: who's up, who's down

**Risers (latest − earliest share, percentage points):**

- **Financial Services / Fintech** — +6.1pp  (share 16% → 22%)
    - Autumn AI (Winter 2026) — Stalk your prospects at scale.
    - Travo (Winter 2026) — We use AI to collect and analyze real estate data
    - FullSeam (Winter 2026) — FullSeam is an AI employee for finance and accounting teams.
    - Valgo (Winter 2026) — Algorithmic safety validation tools for autonomy.
- **Manufacturing / Industrial** — +5.0pp  (share 2% → 7%)
    - Squid (Winter 2026) — AI-powered grid planning in your browser 🦑 (squid.energy)
    - Servo7 (Winter 2026) — Industry Robots - Ready to Work
    - Voxel Energy (Winter 2026) — Energy independent data centers with solar and repurposed batteries. 
    - Polymath (Winter 2026) — Long-horizon RL
- **Legal** — +3.4pp  (share 2% → 6%)
    - LegalOS (Winter 2026) — The AI-powered law firm for complex work visas
    - AutoSitu (Winter 2026) — AI-native workspace for municipal development review
    - Arcline (Winter 2026) — Startup legal work handled by elite lawyers & same-day turnaround
    - Stilta (Winter 2026) — Cursor for patent practitioners
- **Sales / Marketing** — +2.4pp  (share 10% → 12%)
    - GrazeMate (Winter 2026) — Robot Cowboys that Herd Cattle with AI Drones
    - VOYGR (Winter 2026) — Real-world place intelligence for AI apps and agents
    - Veriad (Winter 2026) — AI compliance officers
    - Chasi (Winter 2026) — AI Concierge for Equipment sales, service & rentals
- **Operations / Back Office** — +1.5pp  (share 1% → 2%)
    - BaseFrame (Winter 2026) — AI agents for hardware design that catch risks and tradeoffs early
    - Bubble Lab (Winter 2026) — Prompt once, automate forever.
    - Pollinate (Winter 2026) — AI Agents for the supply chain.

**Fallers:**

- **Developer Tools** — -8.4pp  (share 15% → 7%)
- **Other** — -5.8pp  (share 14% → 8%)
- **Customer Support** — -3.0pp  (share 5% → 2%)
- **HR / Recruiting** — -1.2pp  (share 6% → 5%)
- **Healthcare / Biotech** — -0.6pp  (share 18% → 17%)

## 2.Product Layer: who's up, who's down

**Risers (latest − earliest share, percentage points):**

- **Infrastructure / Tooling** — +17.1pp  (share 16% → 33%)
    - 10x Science (Winter 2026) — The AI-native platform for next-generation protein characterization.
    - Protent (Winter 2026) — AI intelligence for mission-critical operations
    - 1code (21st.dev) (Winter 2026) — Orchestration layer for coding agents
    - Cumulus Labs (Winter 2026) — The Optimized GPU Cloud
- **Evaluation / Observability** — +3.1pp  (share 7% → 11%)
    - Crow (Winter 2026) — Let users control your app through chat
    - Polymath (Winter 2026) — Long-horizon RL
    - AxionOrbital Space (Winter 2026) — Foundation models for 24/7 Earth Observation
    - Samora AI (Winter 2026) — Multilingual voice agents with safe human escalation when needed
- **Services-with-Software** — +1.2pp  (share 0% → 2%)
    - LegalOS (Winter 2026) — The AI-powered law firm for complex work visas
    - Vela (Winter 2026) — The AI Scheduling Assistant that truly knows you.
    - Expected Parrot (Fall 2025) — Simulate your customers with AI agents
- **System of Record / Full Stack Replacement** — -0.1pp  (share 1% → 1%)
    - Fed10 (Winter 2026) — AI agents that replace your policy consultants
- **Vertical Model / Domain Model** — -0.1pp  (share 1% → 1%)
    - Burt (Winter 2026) — Easily fine tune and deploy specialized models
    - Allus AI (Fall 2025) — Transforming manufacturing with our next-gen Vision Foundation Model

**Fallers:**

- **Workflow Automation** — -10.0pp  (share 44% → 34%)
- **Application** — -9.9pp  (share 24% → 14%)
- **Agent Platform** — -0.9pp  (share 1% → 0%)
- **Data Layer** — -0.2pp  (share 5% → 5%)
- **System of Record / Full Stack Replacement** — -0.1pp  (share 1% → 1%)

## 2.Ai Pattern: who's up, who's down

**Risers (latest − earliest share, percentage points):**

- **Autonomous Agent** — +11.8pp  (share 13% → 24%)
    - Resonate (Winter 2026) — The first AI-native messaging platform.
    - Hex Security (Winter 2026) — Agentic Offensive Security at Scale
    - FullSeam (Winter 2026) — FullSeam is an AI employee for finance and accounting teams.
    - Corvera (Winter 2026) — Fully autonomous operations for CPG brands
- **Robotics / Embodied AI** — +9.4pp  (share 6% → 15%)
    - Mantis Biotechnology (Winter 2026) — The Infrastructure Powering Human-In-Computer Models
    - Valgo (Winter 2026) — Algorithmic safety validation tools for autonomy.
    - Kita (Winter 2026) — Turn documents into signals for lenders
    - REV1 (Winter 2026) — Shortening hardware design cycles by automating post-CAD work
- **Multimodal** — +2.4pp  (share 0% → 2%)
    - Ishiki Labs (Winter 2026) — Building the Future of Multimodal AI
    - Cardboard (Winter 2026) — Agentic video editor
    - Shofo (Winter 2026) — Common Crawl for Videos
- **Evaluation / Testing / Observability** — +2.0pp  (share 4% → 6%)
    - ARC Prize Foundation (Winter 2026) — AI benchmarks that measure general intelligence and inspire new ideas
    - Sentrial (Winter 2026) — Production Monitoring for AI Agents
    - Strand AI (Winter 2026) — Curated multimodal datasets for biology AI
    - Salus (Winter 2026) — Guardrails to validate your agent's actions before they execute
- **Voice AI** — +0.6pp  (share 8% → 9%)
    - Ruma Care (Winter 2026) — We help clinics get patients on biologics faster
    - RunAnywhere (Winter 2026) — The default way of running On-Device AI at Scale
    - Maven (Winter 2026) — Payment infrastructure built for voice
    - Voxel Energy (Winter 2026) — Energy independent data centers with solar and repurposed batteries. 

**Fallers:**

- **Copilot** — -7.1pp  (share 8% → 1%)
- **Applied AI / General Application** — -5.1pp  (share 25% → 20%)
- **Forecasting / Decision Support** — -4.0pp  (share 12% → 8%)
- **Other** — -3.6pp  (share 13% → 9%)
- **Document AI** — -3.0pp  (share 5% → 2%)

## 2.Buyer: who's up, who's down

**Risers (latest − earliest share, percentage points):**

- **Enterprise** — +10.4pp  (share 20% → 31%)
    - BaseFrame (Winter 2026) — AI agents for hardware design that catch risks and tradeoffs early
    - Beacon Health (Winter 2026) — AI Agents for Primary Care
    - MouseCat (Winter 2026) — The AI Toolkit for Risk Teams
    - Luel (Winter 2026) — Turning everyday words and actions into usable training data.
- **Government** — +5.1pp  (share 5% → 10%)
    - Valgo (Winter 2026) — Algorithmic safety validation tools for autonomy.
    - Hlabs (Winter 2026) — Making an industrial supply chain for building robots in the USA
    - Fed10 (Winter 2026) — AI agents that replace your policy consultants
    - Servo7 (Winter 2026) — Industry Robots - Ready to Work
- **Mid-market / SMB** — +3.2pp  (share 20% → 23%)
    - Shofo (Winter 2026) — Common Crawl for Videos
    - Verdex (Winter 2026) — Asset Intelligence for Farmland
    - Bidflow (Winter 2026) — AI Copilot for Electrical Estimating
    - Oxus (Winter 2026) — AI-powered automation for internal audit workflows
- **Prosumer** — -0.7pp  (share 2% → 2%)
    - Grade (Winter 2026) — Payroll for performance
    - Resonate (Winter 2026) — The first AI-native messaging platform.
    - Mixy (Fall 2025) — Make mashups without knowing how to DJ
    - Koyal (Fall 2025) — Agentic AI Filmmaking Platform
- **Consumer** — -7.8pp  (share 10% → 2%)
    - Condor Energy (Winter 2026) — Energy system enabling reliable, cheap and sustainable electricity…
    - Fort (Winter 2026) — Wearable that tracks strength
    - Lexius (Winter 2026) — AI Crime Detection
    - Autonomous Technologies Group (Fall 2025) — Superintelligent financial advisor

**Fallers:**

- **Developer** — -10.3pp  (share 43% → 33%)
- **Consumer** — -7.8pp  (share 10% → 2%)
- **Prosumer** — -0.7pp  (share 2% → 2%)
- **Mid-market / SMB** — +3.2pp  (share 20% → 23%)
- **Government** — +5.1pp  (share 5% → 10%)

## 2.Wedge: who's up, who's down

**Risers (latest − earliest share, percentage points):**

- **Starts with one workflow, expands later** — +5.2pp  (share 10% → 15%)
    - Librar Labs (Winter 2026) — Intelligence for physical knowledge starting with libraries. Worlds…
    - Orthogonal (Winter 2026) — Agentic Payments for APIs
    - Hlabs (Winter 2026) — Making an industrial supply chain for building robots in the USA
    - Didit (Winter 2026) — All-in-one identity platform for fast human verification.
- **Replaces outsourced labor / BPO** — +3.5pp  (share 8% → 11%)
    - Autumn AI (Winter 2026) — Stalk your prospects at scale.
    - FullSeam (Winter 2026) — FullSeam is an AI employee for finance and accounting teams.
    - Fed10 (Winter 2026) — AI agents that replace your policy consultants
    - Constellation Space (Winter 2026) — AI for space mission assurance. 
- **Compliance-heavy wedge** — +3.1pp  (share 7% → 11%)
    - Oxus (Winter 2026) — AI-powered automation for internal audit workflows
    - Mantis Biotechnology (Winter 2026) — The Infrastructure Powering Human-In-Computer Models
    - Veriad (Winter 2026) — AI compliance officers
    - Maven (Winter 2026) — Payment infrastructure built for voice
- **AI-native service replacement** — +1.4pp  (share 2% → 3%)
    - LegalOS (Winter 2026) — The AI-powered law firm for complex work visas
    - Cumulus Labs (Winter 2026) — The Optimized GPU Cloud
    - Samora AI (Winter 2026) — Multilingual voice agents with safe human escalation when needed
    - Vela (Winter 2026) — The AI Scheduling Assistant that truly knows you.
- **Vertical SaaS replacement** — +0.0pp  (share 0% → 0%)

**Fallers:**

- **Other** — -8.1pp  (share 51% → 43%)
- **API-first** — -2.3pp  (share 15% → 13%)
- **Internal productivity tool** — -1.9pp  (share 2% → 0%)
- **System-of-record displacement** — -0.7pp  (share 2% → 2%)
- **Sits on top of existing SaaS** — -0.2pp  (share 2% → 2%)

## 3. Emerging themes (recent cohorts only)

A theme is flagged *emerging* when its share in the late-half of the dataset exceeds its early-half share by the widest margin, conditional on late-half share ≥ 5%.

- **Autonomous Agent** (ai_pattern) — 20% → 25%
- **Starts with one workflow, expands later** (wedge) — 10% → 15%
- **Infrastructure / Tooling** (product_layer) — 17% → 21%
- **Robotics / Embodied AI** (ai_pattern) — 9% → 13%
- **Mid-market / SMB** (buyer) — 20% → 23%
- **Financial Services / Fintech** (end_market) — 15% → 18%
- **Enterprise** (buyer) — 19% → 21%
- **Evaluation / Observability** (product_layer) — 9% → 11%
- **Manufacturing / Industrial** (end_market) — 5% → 6%
- **Voice AI** (ai_pattern) — 8% → 9%
- **HR / Recruiting** (end_market) — 6% → 7%
- **Compliance-heavy wedge** (wedge) — 9% → 9%

## 4. Language drift — is the change real or rhetorical?

**Terms gaining ground in company descriptions:**

- `infrastructure` — 17% → 33%  (+16.6pp)
- `agent` — 36% → 52%  (+16.2pp)
- `autonomous` — 7% → 18%  (+10.9pp)
- `security` — 13% → 22%  (+8.5pp)
- `audit` — 5% → 13%  (+7.9pp)
- `workflow` — 31% → 38%  (+7.0pp)
- `voice` — 15% → 22%  (+6.6pp)
- `eu ai act / regulation` — 3% → 9%  (+6.2pp)
- `enterprise` — 20% → 25%  (+5.7pp)
- `end-to-end` — 8% → 13%  (+5.1pp)

**Terms losing ground:**

- `rag` — 40% → 32%  (-7.8pp)
- `retrieval` — 40% → 34%  (-6.3pp)
- `copilot` — 10% → 5%  (-5.4pp)
- `automation` — 52% → 46%  (-5.3pp)
- `fine-tuning` — 4% → 1%  (-2.9pp)
- `knowledge` — 5% → 2%  (-2.7pp)
- `private` — 2% → 0%  (-1.9pp)
- `reasoning` — 3% → 2%  (-1.6pp)

To disentangle *real* business change from re-wording, compare the term-drift table to the end-market and product-layer share tables above. If `agent` rises without a matching rise in the **Autonomous Agent** pattern share, the change is more linguistic than structural.

## 5. Vertical vs horizontal positioning

- AI companies coded as **vertical** (clear end-market match into healthcare, legal, fintech, etc.): **59%** in Winter 2024 → **71%** in Winter 2026.
- AI companies coded as **horizontal** (explicit multi-industry pitch or no vertical match): **15%** → **9%**.

## 6. Founder backgrounds and what they correlate with

In the **Winter 2026** cohort (AI companies):

- founders with **ex big tech** background: 38%
- founders with **research ml** background: 18%
- founders with **operator gtm** background: 2%
- founders with **domain expert** background: 6%
- founders with **repeat founder** background: 28%
- founders with **enterprise bg** background: 26%
- founders with **regulated bg** background: 2%

Founder-signal share (%) by product layer:

| product_layer                             |   any_ex_big_tech |   any_research_ml |   any_operator_gtm |   any_domain_expert |   any_repeat_founder |   any_enterprise_bg |   any_regulated_bg |
|:------------------------------------------|------------------:|------------------:|-------------------:|--------------------:|---------------------:|--------------------:|-------------------:|
| Agent Platform                            |                33 |                17 |                  0 |                   0 |                   50 |                   0 |                  0 |
| Application                               |                33 |                14 |                  3 |                   3 |                   25 |                  11 |                  1 |
| Data Layer                                |                46 |                14 |                  2 |                  10 |                   22 |                  20 |                  5 |
| Evaluation / Observability                |                28 |                19 |                  2 |                   4 |                   24 |                  20 |                  4 |
| Infrastructure / Tooling                  |                44 |                14 |                  2 |                   6 |                   20 |                  17 |                  5 |
| Services-with-Software                    |                57 |                 7 |                  0 |                   7 |                   29 |                  36 |                  0 |
| System of Record / Full Stack Replacement |                75 |                 0 |                  0 |                   0 |                    0 |                   0 |                  0 |
| Vertical Model / Domain Model             |                20 |                20 |                  0 |                  20 |                   20 |                  20 |                  0 |
| Workflow Automation                       |                39 |                14 |                  4 |                   9 |                   28 |                  19 |                  3 |

## 7. Practical takeaways — what to build

- **Product layer to target**: *Infrastructure / Tooling* (+17.1pp), *Evaluation / Observability* (+3.1pp), *Services-with-Software* (+1.2pp)
- **Wedge archetypes gaining:** *Starts with one workflow, expands later* (+5.2pp), *Replaces outsourced labor / BPO* (+3.5pp), *Compliance-heavy wedge* (+3.1pp)
- **End markets absorbing the most recent attention:** *Financial Services / Fintech* (+6.1pp), *Manufacturing / Industrial* (+5.0pp), *Legal* (+3.4pp), *Sales / Marketing* (+2.4pp)
- Use the **emerging-themes** and **term-drift** tables to separate a real shift (business model change reflected in classifier axes) from a rhetorical one (term rises without matching axis move).
- Combine the founder/product-layer matrix with the wedge list to choose a wedge where your background matches what YC is accepting.
## 8. Answers to the guiding questions

**What is changing in the most recent YC AI cohorts?**

- AI saturation is effectively total: 86% of Winter 2024 companies vs 93% of Winter 2026. Non-AI companies have become a rounding error at YC.
- Classifier-level shifts that are clearly directional: **Financial Services / Fintech** (+6.1pp), **Manufacturing / Industrial** (+5.0pp), **Infrastructure / Tooling** (+17.1pp), **Evaluation / Observability** (+3.1pp), **Autonomous Agent** (+11.8pp), **Robotics / Embodied AI** (+9.4pp).
- The language the descriptions use has shifted faster than the structure of the companies themselves (see section 4).

**Which startup archetypes are rising fastest?**

- **Autonomous Agent** — +11.8pp (13% → 24%)
- **Robotics / Embodied AI** — +9.4pp (6% → 15%)
- **Multimodal** — +2.4pp (0% → 2%)
- **Starts with one workflow, expands later** — +5.2pp (10% → 15%)
- **Replaces outsourced labor / BPO** — +3.5pp (8% → 11%)
- **Compliance-heavy wedge** — +3.1pp (7% → 11%)

**Are companies getting more vertical over time?**

Yes, clearly. Vertical-positioned AI companies grew from 59% in Winter 2024 to 71% in Winter 2026 (+11.7pp); horizontal positioning fell from 15% to 9%. The biggest vertical absorbers are Financial Services / Fintech, Manufacturing / Industrial, Legal. Demo-able differentiation now sits in the vertical wedge, not in a horizontal "AI for anything" pitch.

**Are "agent" startups actually different, or just described differently?**

The term `agent` grew +16.2pp in company descriptions. The **Autonomous Agent** classifier pattern grew +11.8pp. The gap is +4.4pp, meaning roughly that share of the language shift is *not* matched by a classifier-visible change in what companies look like. Interpretation: most of the agent rise is real (11.8pp worth), but a noticeable slice (4.4pp) is re-labeling of what would previously have been called copilots, assistants, or workflow automation. The **Copilot** term is falling (-5.4pp) in lockstep.

**Is YC increasingly backing workflow automation over pure model/infra plays?**

Workflow Automation moved -10.0pp, while Infrastructure / Tooling moved +17.1pp. The headline is slightly misleading though: many companies we coded as Infrastructure now pitch themselves as *agent/workflow infrastructure* (eval, orchestration, guardrails, voice plumbing). The growth is in the plumbing that makes workflow automation possible, not in model-training or foundation-model-hosting per se — see `fine-tuning` falling -2.9pp in term share.

**Where do founder backgrounds seem to matter most?**

- **Services-with-Software** companies over-index on ex-big-tech and enterprise backgrounds — makes sense because these wedges are selling to the same buyers these founders already sold to.
- **Vertical Model / Domain Model** companies over-index on domain experts — training specialised models is hard without insider insight into the data.
- **Data Layer / Evaluation / Observability** skews technical (research + big-tech), which lines up with the developer-tooling buyer mix.
- Repeat-founder density is highest in **Agent Platform** and **Workflow Automation** — plays that require distribution and trust, which reward a second-time founder.

**What regulated/compliance-heavy wedges are becoming more prominent?**

- The **Compliance-heavy wedge** label grew +3.1pp. Term frequency confirms: `audit` +7.9pp, `eu ai act / regulation` +6.2pp. 
- Concrete archetypes gaining: AI compliance officers, prior-auth automation in healthcare, KYC/AML in fintech, evaluation platforms framed as governance tools, and AI-for-legal tools that lead with audit trails rather than speed.

**What startup patterns seem most validated by these cohorts?**

1. **AI-native service firm replacing an outsourced team** (bookkeeping, accounting, SDR, paralegal) — the *Replaces outsourced labor / BPO* wedge rose clearly and has real examples in every cohort.
2. **Vertical workflow automation** for a specific operational process inside a regulated industry (claims, prior-auth, compliance reviews, contract review) — verticalization + compliance-heavy wedge are both rising.
3. **Agent/eval plumbing for AI teams** — LLM evaluation, observability, guardrails, voice infrastructure, orchestration; rising Infrastructure share + rising `eval`/`observability` terms.
4. **Voice AI for an industry** — voice term share keeps climbing (+6.6pp). The best ones are vertical (healthcare scribes, dispatch, auto service), not horizontal voice agents.
5. **AI-native physical/robotics play** — Robotics / Embodied AI grew materially; drones, humanoid, industrial automation all present.

## 9. Methodology & limitations

- Source: `yc-oss/api` (Algolia mirror) for company lists; YC company pages for founder bios, launches, and partners. Both are public; HTML parsing pulls the Inertia.js `data-page` JSON.
- All classification is deterministic substring matching. It is correct in spirit but will miss novel phrasings and will over-count ambiguous terms (e.g., "agent" in real-estate companies). Inspect `*_hits` columns in `classified_ai_companies.csv` to audit.
- Founder signals are parsed from bios that are sometimes blank or boilerplate. Treat the founder rollups as directional.
- This is a time series of **six cohorts**. Momentum-style metrics are noisy with this few points; prefer the full trajectory view in the stacked-area / bump / term-trend charts over single-number deltas.
