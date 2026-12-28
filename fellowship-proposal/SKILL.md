---
name: fellowship-proposal
description: >-
  End-to-end PhD research fellowship proposal workflow tailored to CS AI Systems,
  Secure Inference Systems (TEE/FHE/MPC/verifiable inference), and Secure Agent Systems
  (prompt injection, isolation, runtime control) for Google PhD Fellowship, Apple Scholars
  in AI/ML, Meta PhD Fellowship, NVIDIA Graduate Fellowship, NSF GRFP, Microsoft Research
  PhD Fellowship, and Jane Street GRF. Covers compliance matrices, ground-truth source
  verification, causal motivation and 1->2->3 pillar mirroring, unifying-thesis & 3-thrust
  planning, enclosing security-boundary figure design, distilled winning exemplar patterns,
  domain-specific systems/security review rubrics, proposal-mode academic humanization
  (claim-feasibility alignment and AI-tell removal), LaTeX templates, automated
  linting/page-limit/visual-PDF checks, versioned feedback rounds, citation verification
  via citation-checker, and fellowship interview prep. Use whenever drafting, structuring,
  critiquing, humanizing, or formatting a CS systems/security PhD fellowship proposal or
  companion impact/leadership statement.
---

# CS Systems & Security PhD Fellowship Proposal Workflow

A competitive CS PhD fellowship proposal (typically **2–3 pages**) has one job: convince a
mixed panel of researchers (systems, ML, security, theory) that you own a **sharp,
high-leverage technical thesis** backed by **credible momentum** and a **de-risked 2–3 year
execution plan**. It is *not* a mini-survey, a CV in prose, or an incremental paper abstract.

This skill fuses:
- **Opportunity-first governance & compliance discipline** (adapted from `K-Dense-AI/research-grants`),
- **Proposal-mode academic humanization & claim-to-feasibility auditing** (adapted from `AIScientists-Dev/academic-humanizer`),
- **Systems & security communication rigor** (adopted from `top-systems-talk`: get-content-right-first verification, strict causal motivation order, locked canonical vocabulary & `1 → 2 → 3` pillar mirroring, reviewer-proof non-conflated claims, enclosing security-boundary figures, visual PNG inspection, and versioned feedback rounds),
- **CS Systems & Security technical review rubrics** (AI Systems, Secure Inference, Secure Agents),
- **Distilled structural blueprints** from winning fellowships (`Shan Chen` Google PhD '24, `Morgan Klaus Scheuerman` Google/Meta/MSR '21 + applying/interviewing guide, `Jonathan Gregory` NSF GRFP FHE, `MIT EECS` GRFP, `Saurabh Agarwal` AI Systems, `Sahar Abdelnabi` Secure Agents), and
- **Strict-limit LaTeX templates** (`ethancecchetti/nsf-grfp-tex` + clean industry fellowship class) paired with automated linting and pre-submission `citation-checker` verification.

## Pipeline

```text
0. Lock governing opportunity & compliance matrix
1. Get the content right first (verify sources, numbers, baselines; zero fabrication)
2. Architect causal narrative, canonical vocabulary & 1->2->3 page budget before prose
3. Draft prose + truthful Page-1 architecture/security figure + companion statements
4. Panelist critique (domain rubric) + Proposal-mode humanizer pass
5. Compile LaTeX, lint, verify page limits & visually inspect rendered PNGs
6. Audit every citation & claim (citation-checker) + Interview prep (if applicable)
7. Versioned feedback rounds & honest reporting
```

## Tools

All scaffolding, outline verification, linting, PNG inspection, and versioned archiving run
through one unified CLI entry point (mirroring `top-systems-talk`'s `scripts/talk`):

```bash
P=~/.gemini/config/skills/fellowship-proposal/scripts/proposal
$P init --template industry                     # scaffold proposal-project.toml, outline.md & LaTeX
$P check-outline outline.md --max-pages 3       # verify compliance, thesis, vocabulary, 1->2->3 & budget
$P lint proposal.tex                            # AI-tell, acronym, synonym-drift, pillar-order & bib check
$P lint impact.tex --max-words 350              # companion statement hard word-limit gate
$P inspect proposal.tex --pdf proposal.pdf      # pdfinfo page-count gate + 150-DPI PNGs in <out>/inspect/
$P archive --label "before-advisor-review"      # snapshot .tex/.bib/outline/toml/pdf -> <out>/versions/v<N>/
$P grep-stale "A100"                            # purge stale numbers/terms after dropping a tier or baseline
$P out | root                                   # print <out> (default qa/) or proposal project root
```

Supported `--program` presets (auto-loaded from `proposal-project.toml` when present):
`google`, `nsf-grfp`, `nvidia`, `apple`, `meta`, `msr`, `janestreet`. Keep `<out>` (default
`qa/`) out of git (`$P init` automatically appends `qa/` to `.git/info/exclude`).

## Core Contract (Non-Negotiable Rules)

1. **Never fabricate evidence & verify primary sources first.** Never invent preliminary
   numbers, benchmark speedups, papers, awards, collaborators, or advisor letters. Verify
   every claim, table score, arrow, and metric line-by-line against primary sources (code,
   `.tex` result macros/tables, published PDFs—newest first). If a bold claim lacks footing,
   insert an explicit `[NEED: ...]` flag rather than papering over the gap.
2. **Confidentiality & sponsor AI policies.** Fellowship proposals often describe
   unpublished work or manuscripts under double-blind review. Never send unpublished text or
   figures to external cloud APIs. Keep substantive technical ideas applicant-authored and
   verify the live call's AI-use policy.
3. **Strict terminology consistency, no avoidable abbreviations, and natural short nouns.**
   Lock one canonical term (including capitalization) for every actor, asset, system
   component, defense/filter mechanism, metric, and `1 → 2 → 3` pillar in
   `proposal-project.toml` (`[vocabulary]`) and `outline.md`, and reuse those **exact**
   terms verbatim across the entire packet (Motivation, Proposed Research Plan, figures,
   captions, tables, timeline, and companion statements).
   - **No avoidable abbreviations:** Do not coin abbreviations for actors (`MP`, `CO`) or
     introduce specialized acronyms (`TCB`, `IFC`, `DIFC`, `VMM`, `MIG`, `MPS`, `TTFT`,
     `TPOT`, `RCE`, `kLoC`) when plain English is clearer or the term appears only a few
     times. Reserve bare acronyms strictly for universally standard hardware/AI terms
     (`LLM`, `GPU`, `CPU`, `KV`, `TEE`, `API`, `OS`).
   - **Full actor name once → natural short noun thereafter:** Introduce compound actor
     names once with their natural short form—e.g., **model provider (provider)**, **cloud
     operator (operator)**—and use the short noun (**provider**, **operator**) consistently
     throughout the remaining text rather than repeating the full compound name or
     introducing an abbreviation.
   - **Common words and phrases; explain any uncommon term explicitly; keep Motivation high-level:**
     Prefer plain, common words and phrases over niche domain jargon (e.g., use `token`,
     `handle`, `remove secrecy tags`, `invalidated on first use` rather than `capability`,
     `declassify`, `integrity-floor exclusion`, `atomic revocation`). Never introduce an
     uncommon technical term without explaining what it means in plain English right where
     it first appears. In Motivation and Challenges, describe problems using common,
     high-level phrases (*what breaks* and *what guarantee is needed*) rather than
     mechanism-level jargon (such as *attestation*, *unsealing tokens*, or protocol
     primitives); introduce specific mechanisms only in the Proposed Research Plan / Aims.
   - **Zero synonym drift:** Never cycle `users`/`tenants`/`clients`, `provider`/`vendor`,
     `GPU memory`/`VRAM`, or component/defense terms like `filters` vs. `provider checks`
     vs. `check code` vs. `guardrails` vs. `defenses`, or inconsistent casing (`secret
     manager` vs. `Secret Manager`). Zero casual `"we"` when a specific actor acts, and
     define every pillar/term before invoking it in a critique.
4. **Concise, precise text with zero repetitions ("say it once, say it sharp").** In a 2–3
   page proposal, every sentence must add new technical information. Never restate the
   same claim across Intro, Prior Work, Aims, Conclusion, figure captions, or companion
   statements; never follow a sentence with an *"In other words..."* / *"As mentioned
   above..."* paraphrase; never duplicate body text inside figure boxes; cut filler
   adjectives, redundant clauses, and padded lists so every sentence lands crisply (~15–25
   words).
5. **Preserve exact numbers, qualifiers, equations, and citation keys.** Never conflate
   orthogonal metrics in a headline (e.g., separate *memory density* `N×` from *throughput
   parity* up to `K` workers), preserve exact qualifiers (`up to M×`), and never alter a
   measured value, symbol, or `\cite{...}` key during humanization.
6. **A clean build is never a visual check.** Markdown never proves page compliance, and
   `pdflatex` exiting `0` never proves visual quality. Always verify hard PDF page limits
   (`check_proposal.py --pdf`) AND inspect rendered page PNGs (`pdftoppm` + `read_file`).
7. **No fake composite scores & honest final reporting.** When critiquing a proposal, never
   invent numeric scores or funding probabilities; use a structured criterion table
   (`Criterion | Evidence in Draft | Remaining Weakness | Concrete Fix`). In every final
   report, state exact file paths, commands run, word/page counts vs. limits, what was
   verified vs. not verified, and every simplification made relative to primary sources.

---

## Step 0: Project Setup & Governing Opportunity Compliance Matrix

Look for `proposal-project.toml` at the proposal folder root. If none exists, run
`$P init --template industry` (or `--template nsf-grfp`) to scaffold
[proposal-project.example.toml](proposal-project.example.toml) as `proposal-project.toml`,
`outline.md`, and the matching LaTeX starter—keeping `<out>` (`qa/`) excluded from git.

Read [references/fellowship_specs.md](references/fellowship_specs.md) and populate
`proposal-project.toml` + `outline.md` from the live solicitation (mark unverified rules
explicitly if offline):

- **`[project]`:** `program`, `track` (e.g., Google *Systems/Networking* vs.
  *Privacy/Safety/Security* vs. *ML*), `spelling` (`American`/`British`), `sources`
  (papers, `.tex` tables, code—**newest first**), `confidential = true`, `running_example`,
  `deadline`, `call_url`.
- **`[vocabulary]`:** Lock canonical `actors`, `assets`, and `1 → 2 → 3` `pillars` upfront
  so `$P lint` enforces pillar mirroring and flags actor synonym drift automatically.
- **`[target]` & `[colours]` / `[roles]`:** Exact page/word limits (**body-only vs.
  including references**), companion essay word caps (e.g., Google ~350-word Impact &
  Leadership statements), and semantic diagram colors matched to your papers/talks.
- Fill the `## Compliance Matrix` table in `outline.md` before drafting prose.

## Step 1: Get the Content Right First (Source Grounding & Claim Precision)

Read [references/figures_and_precision.md](references/figures_and_precision.md) Section 1.
Before outlining prose, ground every technical claim line-by-line in primary sources:

- **Verify every number, baseline score, and causal mechanism against primary papers/code.**
  Drafts and memories drift from evaluation tables; never let internal `todo:` notes or
  unrun placeholders survive. Score baseline tradeoffs strictly against actual comparison
  tables—never grant a baseline a check by intuition.
- **Separate orthogonal metrics & keep exact qualifiers.** Never merge distinct axes (such
  as `N×` memory density and throughput parity up to `K` workers) into one misleading clause,
  and keep exact qualifiers (`up to M×`, exact workload/hardware conditions). If a hardware
  tier or baseline is dropped during editing, `grep` the entire packet to purge every stale
  derived number.
- **Ground external SOTA baselines:** Use `literature-search-arxiv`,
  `literature-search-openalex`, or `paper-finder` to pull verified metrics/citations.
- **Lock a concrete running example or exploit:** Pick one vivid workload (AI systems),
  protocol scenario (secure inference), or 2-sentence tool-use exploit (secure agents) and
  keep Motivation conceptual (**zero premature testbed benchmark numbers** before Preliminary
  Results / Evaluation).

## Step 2: Architect Causal Narrative, Canonical Vocabulary & Page Budget

Read [references/winning_exemplars.md](references/winning_exemplars.md),
[references/domain_rubrics.md](references/domain_rubrics.md), and
[references/figures_and_precision.md](references/figures_and_precision.md). Lock six
decisions in an outline before writing paragraphs:

1. **One unifying thesis / lens (repeatable in 1 sentence):** A panelist reads 20–40
   applications; give them one sharp sentence to champion you in the room (e.g., *cross-layer
   co-design to eliminate data movement*; *FHE-native architectures instead of post-hoc
   patches*; *architectural data–instruction separation and contextual integrity*).
2. **Locked canonical vocabulary (zero synonym drift):** Define one exact name for every
   actor (`User`, `Model Provider`, `Cloud Operator`—never drifting across
   `users`/`tenants`/`clients`, never using casual `"we"` when a specific party acts),
   every asset, and your 2–3 core challenge/pillar names (`Enforcement`, `Efficiency`,
   `Elasticity`). Reuse those **exact** terms from Page 1 through Timeline & Impact.
3. **Strict causal motivation order (define before use):**
   `Concrete Running Example → Entities, Canonical Requirements & Accurate Directional Threats (exact attacker → victim pairs) → Named Challenges (1, 2, 3) → Baseline Tradeoff Scored Strictly Against Those Exact 3 Terms → Unifying Thesis & Roadmap.`
   Walk one concrete instance *before* introducing abstract formalism.
4. **Strict `1 → 2 → 3` pillar mirroring & non-dominoed aims:**
   - Unfold Overview/Roadmap → Aims 1, 2, 3 → Timeline & Deliverables → Summary/Impact in
     the **exact same `1 → 2 → 3` order**. Never reorder pillars mid-proposal.
   - If a thrust resolves two sub-problems, state both upfront and unfold them in matching
     `(1/2) → (2/2)` order with an explicit payoff echoing each sub-problem.
   - Keep aims **parallel and independently valuable** (Aim 2/3 must not collapse if Aim 1
     hits surprises). For every aim specify: *Question/Outcome (never "Apply method X") →
     Insight/Hypothesis → Mechanism → Concrete Baselines & Metrics → Pitfall/Fallback*.
5. **First-Page Primacy:** By the bottom of Page 1, the reader MUST hold the hook, the
   exact broken assumption/gap, the central thesis, the `1 → 2 → 3` roadmap, and a signal
   of preliminary momentum (~40% momentum / ~60% forward plan).
6. **Explicit Page Budget & Outline Gate:** Allocate exact fractions in `outline.md`
   before drafting (e.g., 3-page Google: Intro 0.35p, Prior Work + Causal Gap + Momentum
   0.55p, Overview Figure 0.25p, Aims 1–3 1.55p, Timeline & Deliverables 0.30p; refs on
   pp. 4–5). Run `$P check-outline outline.md --max-pages <N>` and resolve all errors before
   writing LaTeX. Record any deliberate abstractions under `## Simplifications`.

## Step 3: Draft Prose, Truthful Figures & Companion Statements

- **Choose the matching LaTeX starter:**
  - `templates/nsf-grfp/` — strict 2-page NSF GRFP (`nsf-grfp.cls` adapted from
    `ethancecchetti/nsf-grfp-tex`: 11pt Times, 1-inch margins, compact inline headers).
  - `templates/industry-fellowship/` — clean 2–3 page `pdflatex`/Overleaf-ready template
    for Google, Apple, Meta, NVIDIA, MSR, and Jane Street (plus `companion_statements.tex`
    for Google's ~350-word Impact & Leadership statements).
- **Concise, precise, non-repetitive prose & strict terminology lock:** Use definitive
  active future tense (*"I will design..."*, *"Aim 2 bounds..."*) rather than hesitant
  hedging (*"might"*, *"could"*) in your thesis and aims; put calibrated uncertainty in
  *Pitfalls & Alternatives*. Enforce **strict terminology consistency** (exact locked
  actor/asset/pillar names from `[vocabulary]`, zero synonym drift) and **zero
  repetitions** (every section and sentence introduces new information—never restate the
  Intro hook in Prior Work, Aims, Conclusion, or Impact Statement, and cut *"In other
  words"* / *"As mentioned above"* filler). Spell out specialized acronyms (`RCE`, `TCB`,
  `RO`, `VRAM`, `TTFT`, `DIFC`, `IPC`, `kLoC`) on first use—or replace them with concise
  plain English (`engine exploits`, `trusted core`, `GPU memory`) for broad CS panels.
- **Design 1 truthful, high-signal figure** (follow
  [references/figures_and_precision.md](references/figures_and_precision.md)):
  - **Enclosing enforcement boundaries:** Draw a Trusted Monitor / Enclave as a **soft
    green enclosing perimeter** around confined components and route blocked red dashed
    arrows trying to **escape outside** toward explicit external targets (`Provider /
    Outside`, `User / Outside`), intercepted on the border by white-haloed red `×` badges.
    Never draw a blocked red `×` arrow pointing *into* the Monitor.
  - **No picture claims anything false:** Every arrow, boundary, and state drawn must exist
    in the real system. Replace cryptic YAML/API syntax (`guard: []`, `seal(cap, k)`) with
    plain-English numbered steps (`1. → 2. → 3.`), lock semantic colors consistently across
    the figure, and pair colors with greyscale-safe labels/symbols (`●`, `■`, `×`).
- **Include Timeline & Deliverables (Google/NVIDIA/Apple):** Follow Shan Chen's winning
  pattern—overlapping month ranges (`Months 1–8`, `Months 6–16`, `Months 14–24`) paired
  with concrete open-source code/benchmarks and target venues.

## Step 4: Domain-Specific Panelist Critique & Proposal-Mode Humanization

Run **two distinct passes**—never merge them:

### Pass A: Adversarial Systems/Security Panelist Review
Load [references/domain_rubrics.md](references/domain_rubrics.md) and audit against the
applicant's track(s) (AI Systems, Secure Inference, Secure Agents, or hybrid):
- Verify causal motivation order, locked canonical terms, `1 → 2 → 3` pillar mirroring,
  non-conflated evaluation claims, threat-model/TCB completeness, and adaptive evaluation.
- Output a `Criterion | Evidence in Draft | Remaining Weakness | Concrete Revision` table.

### Pass B: Proposal-Mode Academic Humanization
Load [references/humanizer_and_craft.md](references/humanizer_and_craft.md):
1. Strip AI-writing tells (em-dashes, hype clichés, formulaic openers, empty intensifiers,
   citation dumps, clause-stacked >30-word sentences) **without** casualizing or flattening
   legitimate fellowship vision.
2. **Enforce strict terminology consistency & zero repetitions:** Audit the entire draft
   for synonym drift against `[vocabulary]` (actors, assets, pillars, metrics) and cut
   every repeated claim, restated sentence, redundant filler clause, and prose-vs-caption
   duplication so every word earns its space.
3. Enforce **Claim ↔ Feasibility**: every ambitious promise sits beside real footing
   (preliminary data, prior paper, classical protocol/bound, or staged de-risking).
4. Fix proposal anti-patterns: vague importance, method-as-aim, dominoed aims, boilerplate
   Broader Impacts, and hedged central hypotheses.
5. Confirm in a short change log that zero numbers, qualifiers, equations, or citation keys
   changed.

## Step 5: Compile, Lint, Verify Page Limits & Visually Inspect Rendered PNGs

1. Run `$P lint proposal.tex` (reads `proposal-project.toml` automatically) and fix every
   hard error (missing required headings, `[NEED: ...]` / `todo:` leaks, undefined `.bib`
   keys, companion word overruns) and audit warnings (AI tells, em-dashes, **repeated
   phrases / near-duplicate sentences / repetition tells**, undefined acronyms, **synonym
   drift & forbidden synonyms**, `1 → 2 → 3` pillar-order mismatch, citation dumps).
2. Compile via `pdflatex` / `latexmk` (or Overleaf if local TeX is absent) and run
   `$P inspect proposal.tex --pdf proposal.pdf` to enforce the hard `pdfinfo` page limit
   AND render every compiled page to 150-DPI PNGs in `<out>/inspect/proposal/page-N.png`.
3. **Visual PNG inspection (mandatory):** Inspect every rendered PNG via `read_file`:
   check readable figure labels (≥ 8.5–9 pt at printed scale), muted-grey baselines vs.
   high-contrast system series with on-chart callouts, zero dense walls of text, zero margin
   overflows, clean widows/orphans, accurate arrow directions, and greyscale legibility.

## Step 6: Pre-Submission Citation Audit & Interview Prep

- **Mandatory bibliography check:** Run the installed `citation-checker` skill on the
  compiled PDF or `.tex` + `.bib` to verify every reference's metadata and verify that each
  cited paper genuinely supports the claim attributed to it.
- **If the fellowship interviews** (e.g., Microsoft Research, Hertz, industry finals): use
  the interview checklist in [references/fellowship_specs.md](references/fellowship_specs.md)
  (Morgan Klaus's faculty-style 1-on-1 playbook).

## Step 7: Versioned Feedback Rounds & Honest Reporting

Treat advisor or user feedback bundles as a strict engineering specification (adopted from
`top-systems-talk`):

1. **Snapshot first.** Run `$P archive --label "before-feedback"` *before* editing so
   `<out>/versions/v<N>-before-feedback/` preserves the previous `.tex`, `.bib`,
   `outline.md`, `proposal-project.toml`, and `.pdf`.
2. **Convert feedback into numbered items** mapped to sections of `outline.md` and
   `proposal.tex`. Preserve any exact user or advisor phrasing verbatim where given.
3. **Promote general complaints into proposal-wide rules.** *"Too much jargon"*, *"unclear
   threat boundary"*, *"claims feel conflated"*: fix across **every** section and figure—not
   just one sentence—and run `$P grep-stale <term>` whenever a removed baseline, hardware
   tier, or renamed term must be purged globally.
4. **Re-run `$P lint` + `$P inspect`** after every round so edits never silently push the
   PDF past the hard page limit.
5. **Report item by item & honestly:** Report each feedback item as `done`, `done
   differently (and why)`, or `decision needed` (putting open decisions first), followed by
   exact file links, word/page counts, verified vs. unverified items, and any simplifications
   relative to primary sources.

---

## Reference Library (Load On Demand)

| File | Read when |
|---|---|
| [references/fellowship_specs.md](references/fellowship_specs.md) | Checking page/word limits, compliance matrices, companion essays (Google Impact/Leadership, Meta Summary), recommenders, and interview prep |
| [references/figures_and_precision.md](references/figures_and_precision.md) | Applying `top-systems-talk` rules to proposals: source verification, non-conflated claims, causal motivation order, `1 → 2 → 3` pillar mirroring, enclosing security-boundary figures, and rendered-PNG QA |
| [references/domain_rubrics.md](references/domain_rubrics.md) | Reviewing or drafting technical depth for **AI Systems**, **Secure Inference Systems**, or **Secure Agent Systems** |
| [references/humanizer_and_craft.md](references/humanizer_and_craft.md) | Running the **Proposal-Mode Academic Humanizer** pass (AI-tell catalog, Claim↔Feasibility rules, proposal anti-patterns) |
| [references/winning_exemplars.md](references/winning_exemplars.md) | Studying distilled paragraph-level blueprints from Shan Chen (Google '24), Morgan Klaus (Google/Meta/MSR '21 + Medium guide), Saurabh Agarwal, Jonathan Gregory, Sahar Abdelnabi, and MIT EECS |
| `templates/nsf-grfp/` | Starting a strict 2-page NSF GRFP Research Plan in LaTeX (`ethancecchetti/nsf-grfp-tex` class) |
| `templates/industry-fellowship/` | Starting a 2–3 page Google, Apple, Meta, NVIDIA, MSR, or Jane Street proposal + companion statements in LaTeX |
| `proposal-project.example.toml` | Per-application manifest locking sponsor track, sources, canonical actors/assets/pillars, palette, and page limits |
| `scripts/proposal` | Unified CLI (`init`, `check-outline`, `lint`, `inspect`, `archive`, `grep-stale`, `out`, `root`) |
| `scripts/check_outline.py` | Pre-draft outline validator (compliance matrix, thesis, vocabulary, causal motivation, `1→2→3` aims, page budget, simplifications) |
| `scripts/check_proposal.py` | Static linter (AI tells, acronyms, synonym drift, pillar order, `.bib`, word limits, `pdfinfo` page gate, 150-DPI PNG renderer) |
