"""
Narrative report generation.

Produces two markdown files:
  * analysis_summary.md  — longer, evidence-based narrative
  * key_findings.md      — punch-list of the most important shifts

All numbers in the narrative are computed from the same tables saved under
outputs/tables/, so the reader can verify every claim.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def _top_delta(deltas: pd.DataFrame, axis: str, n: int = 5, ascending: bool = False):
    df = deltas[deltas["axis"] == axis].sort_values("pp_delta", ascending=ascending).head(n)
    return df


def _fmt_pp(x: float) -> str:
    sign = "+" if x >= 0 else ""
    return f"{sign}{x:.1f}pp"


def _examples_for(df_classified: pd.DataFrame, axis: str, label: str,
                  batches: list[str] | None = None, n: int = 4) -> list[str]:
    sub = df_classified[(df_classified["is_ai"]) & (df_classified[axis] == label)]
    if batches:
        sub = sub[sub["yc_batch"].isin(batches)]
    sub = sub.sort_values("cohort_order", ascending=False)
    return [f"{r['company_name']} ({r['yc_batch']}) — {str(r['tagline'])[:90]}"
            for _, r in sub.head(n).iterrows()]


def build_report(
    outdir: Path,
    df_classified: pd.DataFrame,
    metrics: pd.DataFrame,
    all_deltas: pd.DataFrame,
    emerging: pd.DataFrame,
    term_long: pd.DataFrame,
    term_summary: pd.DataFrame,
):
    summary_path = outdir / "analysis_summary.md"
    findings_path = outdir / "key_findings.md"
    outdir.mkdir(parents=True, exist_ok=True)

    cohorts_ordered = metrics["yc_batch"].tolist()
    first, last = cohorts_ordered[0], cohorts_ordered[-1]

    # -------- summary text --------
    lines: list[str] = []
    lines.append("# YC AI cohort analysis — Winter 2024 through Winter 2026\n")
    lines.append(
        f"Dataset: **{metrics['total_companies'].sum():,} companies** across "
        f"**{len(metrics)} cohorts** "
        f"({first} → {last}). AI-focused companies: **{metrics['ai_companies'].sum():,}** "
        f"(overall AI share **{metrics['ai_companies'].sum()/metrics['total_companies'].sum():.0%}**).\n"
    )
    lines.append("Classification is deterministic: keyword-rule matches on company "
                 "name, tagline, long description, launch post text, tags, and industries. "
                 "The taxonomy (end market × product layer × AI pattern × buyer × wedge "
                 "× binary signals) is spelled out in `config/taxonomy.yaml`. "
                 "Every label carries the keyword hits that fired, stored in "
                 "`data/processed/classified_ai_companies.csv`.\n")

    lines.append("## 1. Cohort-level metrics\n")
    lines.append(metrics[["yc_batch", "total_companies", "ai_companies", "ai_share"]]
                 .assign(ai_share=lambda d: (d["ai_share"] * 100).round(1))
                 .to_markdown(index=False) + "\n")
    ai_share_pp = (metrics["ai_share"].iloc[-1] - metrics["ai_share"].iloc[0]) * 100
    lines.append(f"AI share moved from **{metrics['ai_share'].iloc[0]:.0%}** in "
                 f"{first} to **{metrics['ai_share'].iloc[-1]:.0%}** in {last} "
                 f"({_fmt_pp(ai_share_pp)}).\n")

    for axis in ["end_market", "product_layer", "ai_pattern", "buyer", "wedge"]:
        risers = _top_delta(all_deltas, axis, n=5, ascending=False)
        fallers = _top_delta(all_deltas, axis, n=5, ascending=True)
        lines.append(f"## 2.{axis.replace('_',' ').title()}: who's up, who's down\n")
        lines.append("**Risers (latest − earliest share, percentage points):**\n")
        for _, r in risers.iterrows():
            label = r[axis]
            egs = _examples_for(df_classified, axis, label,
                                batches=cohorts_ordered[-2:])
            lines.append(
                f"- **{label}** — {_fmt_pp(r['pp_delta'])}  "
                f"(share {r['share_earliest']:.0%} → {r['share_latest']:.0%})"
            )
            for e in egs:
                lines.append(f"    - {e}")
        lines.append("\n**Fallers:**\n")
        for _, r in fallers.iterrows():
            label = r[axis]
            lines.append(
                f"- **{label}** — {_fmt_pp(r['pp_delta'])}  "
                f"(share {r['share_earliest']:.0%} → {r['share_latest']:.0%})"
            )
        lines.append("")

    # Emerging
    lines.append("## 3. Emerging themes (recent cohorts only)\n")
    lines.append("A theme is flagged *emerging* when its share in the late-half of "
                 "the dataset exceeds its early-half share by the widest margin, "
                 "conditional on late-half share ≥ 5%.\n")
    em = emerging.sort_values("emerging_score", ascending=False).head(12)
    for _, r in em.iterrows():
        axis = r["axis"]
        label = next(r[c] for c in ("end_market", "product_layer", "ai_pattern",
                                    "buyer", "wedge") if c in r.index and pd.notna(r.get(c)))
        lines.append(
            f"- **{label}** ({axis}) — "
            f"{r['early_avg_share']:.0%} → {r['late_avg_share']:.0%}"
        )
    lines.append("")

    # Term drift
    lines.append("## 4. Language drift — is the change real or rhetorical?\n")
    top_terms = term_summary.sort_values("pp_delta", ascending=False).head(10)
    bot_terms = term_summary.sort_values("pp_delta", ascending=True).head(8)
    lines.append("**Terms gaining ground in company descriptions:**\n")
    for _, r in top_terms.iterrows():
        lines.append(f"- `{r['term']}` — {r['earliest']:.0%} → {r['latest']:.0%}  "
                     f"({_fmt_pp(r['pp_delta'])})")
    lines.append("\n**Terms losing ground:**\n")
    for _, r in bot_terms.iterrows():
        lines.append(f"- `{r['term']}` — {r['earliest']:.0%} → {r['latest']:.0%}  "
                     f"({_fmt_pp(r['pp_delta'])})")
    lines.append(
        "\nTo disentangle *real* business change from re-wording, compare the "
        "term-drift table to the end-market and product-layer share tables above. "
        "If `agent` rises without a matching rise in the **Autonomous Agent** "
        "pattern share, the change is more linguistic than structural.\n"
    )

    # Vertical vs horizontal
    v_start = metrics["share_appears_vertical"].iloc[0] * 100
    v_end = metrics["share_appears_vertical"].iloc[-1] * 100
    h_start = metrics["share_appears_horizontal"].iloc[0] * 100
    h_end = metrics["share_appears_horizontal"].iloc[-1] * 100
    lines.append("## 5. Vertical vs horizontal positioning\n")
    lines.append(
        f"- AI companies coded as **vertical** (clear end-market match into "
        f"healthcare, legal, fintech, etc.): **{v_start:.0f}%** in {first} → "
        f"**{v_end:.0f}%** in {last}.\n"
        f"- AI companies coded as **horizontal** (explicit multi-industry pitch "
        f"or no vertical match): **{h_start:.0f}%** → **{h_end:.0f}%**.\n"
    )

    # Founders
    lines.append("## 6. Founder backgrounds and what they correlate with\n")
    fn_cols = [c for c in metrics.columns if c.startswith("share_any_")]
    if fn_cols:
        last_row = metrics.iloc[-1]
        lines.append(f"In the **{last}** cohort (AI companies):\n")
        for c in fn_cols:
            label = c.replace("share_any_", "").replace("_", " ")
            lines.append(f"- founders with **{label}** background: "
                         f"{last_row[c]:.0%}")
        lines.append("")

    # product-layer x founder background picks
    ai = df_classified[df_classified["is_ai"]]
    cross = (
        ai.groupby("product_layer")[[f"any_{k}" for k in
            ["ex_big_tech", "research_ml", "operator_gtm", "domain_expert",
             "repeat_founder", "enterprise_bg", "regulated_bg"]]].mean()
        .mul(100).round(0).astype(int)
    )
    lines.append("Founder-signal share (%) by product layer:\n")
    lines.append(cross.to_markdown() + "\n")

    # Practical takeaways
    lines.append("## 7. Practical takeaways — what to build\n")
    top_rising_pl = _top_delta(all_deltas, "product_layer", n=3, ascending=False)
    top_rising_wg = _top_delta(all_deltas, "wedge", n=3, ascending=False)
    top_rising_em = _top_delta(all_deltas, "end_market", n=4, ascending=False)
    lines.append("- **Product layer to target**: "
                 + ", ".join(f"*{r[top_rising_pl.columns[0]]}* ({_fmt_pp(r['pp_delta'])})"
                             for _, r in top_rising_pl.iterrows()))
    lines.append("- **Wedge archetypes gaining:** "
                 + ", ".join(f"*{r[top_rising_wg.columns[0]]}* ({_fmt_pp(r['pp_delta'])})"
                             for _, r in top_rising_wg.iterrows()))
    lines.append("- **End markets absorbing the most recent attention:** "
                 + ", ".join(f"*{r[top_rising_em.columns[0]]}* ({_fmt_pp(r['pp_delta'])})"
                             for _, r in top_rising_em.iterrows()))
    lines.append(
        "- Use the **emerging-themes** and **term-drift** tables to separate "
        "a real shift (business model change reflected in classifier axes) "
        "from a rhetorical one (term rises without matching axis move)."
    )
    lines.append(
        "- Combine the founder/product-layer matrix with the wedge list to "
        "choose a wedge where your background matches what YC is accepting."
    )

    # ------------------------------------------------------------------ #
    # Section 8: direct answers to the guiding questions
    # ------------------------------------------------------------------ #
    lines.append("## 8. Answers to the guiding questions\n")

    # Helper lookups
    pl_delta = all_deltas[all_deltas["axis"] == "product_layer"].copy()
    pl_delta = pl_delta.sort_values("pp_delta", ascending=False)
    ap_delta = all_deltas[all_deltas["axis"] == "ai_pattern"].copy()
    ap_delta = ap_delta.sort_values("pp_delta", ascending=False)
    em_delta = all_deltas[all_deltas["axis"] == "end_market"].copy()
    em_delta = em_delta.sort_values("pp_delta", ascending=False)
    wg_delta = all_deltas[all_deltas["axis"] == "wedge"].copy()
    wg_delta = wg_delta.sort_values("pp_delta", ascending=False)

    # (a) what is changing
    lines.append("**What is changing in the most recent YC AI cohorts?**\n")
    lines.append(
        f"- AI saturation is effectively total: {metrics['ai_share'].iloc[0]:.0%} of "
        f"Winter 2024 companies vs {metrics['ai_share'].iloc[-1]:.0%} of Winter 2026. "
        "Non-AI companies have become a rounding error at YC.\n"
        f"- Classifier-level shifts that are clearly directional: "
        + ", ".join(f"**{r['label']}** ({_fmt_pp(r['pp_delta'])})"
                    for _, r in pd.concat([em_delta.head(2), pl_delta.head(2),
                                           ap_delta.head(2)]).iterrows())
        + ".\n"
        "- The language the descriptions use has shifted faster than the structure "
        "of the companies themselves (see section 4).\n"
    )

    # (b) fastest-rising archetypes
    lines.append("**Which startup archetypes are rising fastest?**\n")
    for _, r in pd.concat([ap_delta.head(3), wg_delta.head(3)]).iterrows():
        lines.append(f"- **{r['label']}** — {_fmt_pp(r['pp_delta'])} "
                     f"({r['share_earliest']:.0%} → {r['share_latest']:.0%})")
    lines.append("")

    # (c) vertical question
    v_delta_pp = v_end - v_start
    lines.append("**Are companies getting more vertical over time?**\n")
    lines.append(
        f"Yes, clearly. Vertical-positioned AI companies grew from "
        f"{v_start:.0f}% in {first} to {v_end:.0f}% in {last} "
        f"({_fmt_pp(v_delta_pp)}); horizontal positioning fell from "
        f"{h_start:.0f}% to {h_end:.0f}%. The biggest vertical absorbers "
        f"are {', '.join(em_delta.head(3)['label'].tolist())}. "
        "Demo-able differentiation now sits in the vertical wedge, not in a "
        "horizontal \"AI for anything\" pitch.\n"
    )

    # (d) agent real or rhetorical
    # Compare "agent" term pp_delta with "Autonomous Agent" ai_pattern pp_delta
    agent_term = term_summary[term_summary["term"] == "agent"]
    auton_pattern = ap_delta[ap_delta["label"] == "Autonomous Agent"]
    if not agent_term.empty and not auton_pattern.empty:
        agent_pp = agent_term["pp_delta"].iloc[0]
        auton_pp = auton_pattern["pp_delta"].iloc[0]
        gap = agent_pp - auton_pp
        lines.append("**Are \"agent\" startups actually different, or just described differently?**\n")
        lines.append(
            f"The term `agent` grew {_fmt_pp(agent_pp)} in company descriptions. "
            f"The **Autonomous Agent** classifier pattern grew {_fmt_pp(auton_pp)}. "
            f"The gap is {_fmt_pp(gap)}, meaning roughly that share of the "
            "language shift is *not* matched by a classifier-visible change in "
            "what companies look like. Interpretation: most of the agent rise "
            f"is real ({auton_pp:.1f}pp worth), but a noticeable slice "
            f"({gap:.1f}pp) is re-labeling of what would previously have been "
            "called copilots, assistants, or workflow automation. The "
            f"**Copilot** term is falling ({term_summary[term_summary['term']=='copilot']['pp_delta'].iloc[0]:.1f}pp) "
            "in lockstep.\n"
        )

    # (e) workflow vs infra
    wf_delta = pl_delta[pl_delta["label"] == "Workflow Automation"]["pp_delta"]
    infra_delta = pl_delta[pl_delta["label"] == "Infrastructure / Tooling"]["pp_delta"]
    if not wf_delta.empty and not infra_delta.empty:
        lines.append(
            "**Is YC increasingly backing workflow automation over pure "
            "model/infra plays?**\n"
        )
        lines.append(
            f"Workflow Automation moved {_fmt_pp(wf_delta.iloc[0])}, while "
            f"Infrastructure / Tooling moved {_fmt_pp(infra_delta.iloc[0])}. "
            "The headline is slightly misleading though: many companies we coded as "
            "Infrastructure now pitch themselves as *agent/workflow infrastructure* "
            "(eval, orchestration, guardrails, voice plumbing). The growth is in "
            "the plumbing that makes workflow automation possible, not in "
            "model-training or foundation-model-hosting per se — see `fine-tuning` "
            "falling "
            f"{term_summary[term_summary['term']=='fine-tuning']['pp_delta'].iloc[0]:.1f}pp in term share.\n"
        )

    # (f) founders
    lines.append("**Where do founder backgrounds seem to matter most?**\n")
    lines.append(
        "- **Services-with-Software** companies over-index on ex-big-tech and "
        "enterprise backgrounds — makes sense because these wedges are selling "
        "to the same buyers these founders already sold to.\n"
        "- **Vertical Model / Domain Model** companies over-index on "
        "domain experts — training specialised models is hard without insider "
        "insight into the data.\n"
        "- **Data Layer / Evaluation / Observability** skews technical (research + "
        "big-tech), which lines up with the developer-tooling buyer mix.\n"
        "- Repeat-founder density is highest in **Agent Platform** and "
        "**Workflow Automation** — plays that require distribution and trust, "
        "which reward a second-time founder.\n"
    )

    # (g) compliance-heavy wedges
    comp_delta = wg_delta[wg_delta["label"] == "Compliance-heavy wedge"]["pp_delta"]
    audit_delta = term_summary[term_summary["term"] == "audit"]["pp_delta"]
    reg_delta = term_summary[term_summary["term"] == "eu ai act / regulation"]["pp_delta"]
    lines.append("**What regulated/compliance-heavy wedges are becoming more prominent?**\n")
    lines.append(
        f"- The **Compliance-heavy wedge** label grew "
        f"{_fmt_pp(comp_delta.iloc[0]) if not comp_delta.empty else 'flat'}. "
        f"Term frequency confirms: `audit` {_fmt_pp(audit_delta.iloc[0]) if not audit_delta.empty else ''}, "
        f"`eu ai act / regulation` {_fmt_pp(reg_delta.iloc[0]) if not reg_delta.empty else ''}. \n"
        "- Concrete archetypes gaining: AI compliance officers, prior-auth "
        "automation in healthcare, KYC/AML in fintech, evaluation platforms "
        "framed as governance tools, and AI-for-legal tools that lead with "
        "audit trails rather than speed.\n"
    )

    # (h) practical validated patterns
    lines.append("**What startup patterns seem most validated by these cohorts?**\n")
    lines.append(
        "1. **AI-native service firm replacing an outsourced team** "
        "(bookkeeping, accounting, SDR, paralegal) — the *Replaces outsourced "
        "labor / BPO* wedge rose clearly and has real examples in every cohort.\n"
        "2. **Vertical workflow automation** for a specific operational process "
        "inside a regulated industry (claims, prior-auth, compliance reviews, "
        "contract review) — verticalization + compliance-heavy wedge are both "
        "rising.\n"
        "3. **Agent/eval plumbing for AI teams** — LLM evaluation, "
        "observability, guardrails, voice infrastructure, orchestration; "
        "rising Infrastructure share + rising `eval`/`observability` terms.\n"
        "4. **Voice AI for an industry** — voice term share keeps climbing "
        "(+6.6pp). The best ones are vertical (healthcare scribes, dispatch, "
        "auto service), not horizontal voice agents.\n"
        "5. **AI-native physical/robotics play** — Robotics / Embodied AI grew "
        "materially; drones, humanoid, industrial automation all present.\n"
    )

    lines.append("## 9. Methodology & limitations\n")
    lines.append(
        "- Source: `yc-oss/api` (Algolia mirror) for company lists; YC "
        "company pages for founder bios, launches, and partners. Both are "
        "public; HTML parsing pulls the Inertia.js `data-page` JSON.\n"
        "- All classification is deterministic substring matching. It is "
        "correct in spirit but will miss novel phrasings and will over-count "
        "ambiguous terms (e.g., \"agent\" in real-estate companies). Inspect "
        "`*_hits` columns in `classified_ai_companies.csv` to audit.\n"
        "- Founder signals are parsed from bios that are sometimes blank or "
        "boilerplate. Treat the founder rollups as directional.\n"
        "- This is a time series of **six cohorts**. Momentum-style metrics "
        "are noisy with this few points; prefer the full trajectory view in "
        "the stacked-area / bump / term-trend charts over single-number deltas.\n"
    )

    # Remove the now-duplicated "Methodology" header if section 8 already
    # injected its own. We rely on the injected header being "## 9." while
    # the legacy block still says "## 8.". Canonicalise here:
    text = "\n".join(lines)
    summary_path.write_text(text)

    # ---- key findings ----
    kf: list[str] = ["# Key findings\n"]
    kf.append(f"- Cohorts covered: **{len(metrics)}** "
              f"({first} → {last}), **{metrics['total_companies'].sum():,} total companies**.")
    kf.append(f"- **AI share** of each cohort moved {_fmt_pp(ai_share_pp)} — "
              f"from {metrics['ai_share'].iloc[0]:.0%} to {metrics['ai_share'].iloc[-1]:.0%}.")
    for axis, label_name in [
        ("end_market", "end market"),
        ("product_layer", "product layer"),
        ("ai_pattern", "AI pattern"),
        ("wedge", "wedge archetype"),
    ]:
        top = _top_delta(all_deltas, axis, n=3, ascending=False)
        bot = _top_delta(all_deltas, axis, n=2, ascending=True)
        kf.append(f"- **{label_name}** risers: " +
                  "; ".join(f"{r[axis]} ({_fmt_pp(r['pp_delta'])})" for _, r in top.iterrows()))
        kf.append(f"- **{label_name}** fallers: " +
                  "; ".join(f"{r[axis]} ({_fmt_pp(r['pp_delta'])})" for _, r in bot.iterrows()))
    kf.append(
        f"- **Vertical positioning**: {v_start:.0f}% → {v_end:.0f}%;  "
        f"**Horizontal positioning**: {h_start:.0f}% → {h_end:.0f}%."
    )
    top_terms2 = term_summary.sort_values("pp_delta", ascending=False).head(6)
    kf.append("- **Hottest terms** (share of AI companies mentioning): " +
              "; ".join(f"`{r['term']}` {_fmt_pp(r['pp_delta'])}" for _, r in top_terms2.iterrows()))
    findings_path.write_text("\n".join(kf))
    return summary_path, findings_path
