# Proposal-Mode Academic Humanizer & Writing Principles

Distilled from `AIScientists-Dev/academic-humanizer` (Layers 1–6) and
`K-Dense-AI/research-grants` (`writing_principles.md`), tailored specifically for **2–3 page
CS PhD fellowship proposals**.

---

## Core Principle: Proposal Mode vs. Paper Mode

A fellowship proposal is **not** a conference paper. Papers sell finished results; proposals
sell **vision + feasibility**.

- **Do NOT flatten legitimate proposal vision.** Ambition framing (*"long-term vision"*,
  *"establish a foundation"*, *"paradigm shift from patching to provable-by-design"*) is
  expected and rewarded—**provided** every ambitious claim is anchored in concrete
  feasibility evidence.
- **Enforce `Claim ↔ Feasibility` discipline:** For every aim and promised outcome, ask:
  *What makes a skeptical panelist believe this student can actually deliver it in 2–3 years?*
  Attach real footing beside the claim (preliminary results, prior publication, classical
  protocol/bound, open-source prototype, or staged de-risking). Never invent missing footing;
  flag it with `[NEED: ...]` for the applicant.
- **Never alter a number, equation, or citation key.** Preserve exact technical definitions,
  formal symbols, and honest calibrated hedging in Approach/Risk sections.

---

## 0. Two Hard Editorial Laws: Strict Terminology Consistency & Zero Repetitions

Adopted directly from `top-systems-talk` and enforced on every drafting and revision pass:

### Law A — Strict Terminology Consistency, No Avoidable Abbreviations & Natural Short Nouns
- Lock **one exact canonical term** (including capitalization) for every actor, asset
  (`user prompts`, `model weights`, `KV cache`), system component & defense mechanism
  (`filters`, `gate`, `Secret Manager`, `Trusted Reference Monitor`), metric, and core
  pillar (`1. Enforcement`, `2. Efficiency`, `3. Elasticity`) in `proposal-project.toml`
  (`[vocabulary]`) before writing prose.
- **No avoidable abbreviations; use natural short nouns for compound actors:** Do not coin
  abbreviations for actors (`MP`, `CO`) or clutter prose with specialized acronyms (`TCB`,
  `IFC`, `VMM`, `MIG`, `MPS`, `TTFT`, `TPOT`, `RCE`) when plain English reads more cleanly.
  Instead, introduce compound actor names once—e.g., **model provider (provider)** and
  **cloud operator (operator)**—and use **provider** and **operator** consistently in all
  following text. Reserve bare acronyms strictly for universally known terms (`LLM`, `GPU`,
  `CPU`, `KV`, `TEE`, `API`, `OS`).
- **Common words and phrases; explain any uncommon term explicitly; keep Motivation high-level:**
  Write for a broad CS panel using everyday words and phrases instead of niche jargon (e.g.,
  `capability` → `token`, `integrity-floor exclusion` → `required provider approval`,
  `declassify` → `remove secrecy tags`, `atomic revocation` → `invalidated immediately after
  first use`). Whenever an uncommon technical term is genuinely needed, explain it
  explicitly in plain English on first use. In Motivation and Challenges, explain problems
  using common, high-level phrases (*what can go wrong* and *what guarantee is required*,
  such as *"generic credentials risk unauthorized reuse, and user rules added afterward must
  not weaken the provider's earlier guarantees"*) instead of premature mechanism terms
  (such as *attestation* or low-level protocol primitives); save mechanisms for the Aims.
- **Zero elegant variation / synonym drift across ALL sections & figures:** Never cycle
  synonyms for the same referent across Motivation, Aims, Figures, Tables, or Timeline
  (`users` → `tenants` → `clients`; `provider` → `model owner` → `vendor`; `GPU memory` →
  `VRAM`; `filters` → `provider checks` → `check code` → `defenses` → `guardrails`; `gate`
  → `Model Gate`; `secret manager` → `Secret Manager`; `LLM agent` → `AI agent` →
  `autonomous assistant`). Exact repetition of technical nouns is *clarity*, not poor style.
- **Cross-section audit before compiling:** Run `proposal lint` (which checks both
  `SYNONYM_GROUPS` and `[vocabulary].forbidden_synonyms`) and verify via `grep` that every
  component/defense noun uses one locked term from Page 1 through Timeline & Table 1.
- **Exact actor attribution:** Never slip into casual `"we"` when a specific system party
  (`Model Provider`, `Cloud Operator`, `Trusted Monitor`) performs an action.
- **Define before use:** Never invoke a pillar name or specialized acronym in a critique
  before introducing and defining it.

### Law B — Concise & Precise Text Without Any Repetitions ("Say It Once, Say It Sharp")
Every line in a 2–3 page fellowship proposal costs scarce real estate. **Every sentence
must carry net-new technical information.**
- **Zero cross-section restatement:**
  - Do *not* re-explain the Motivation hook in Prior Work, Aims, or Conclusion.
  - Do *not* copy-paste the Proposal abstract into the Google Impact Statement (Impact
    speaks to broad societal/industry stakes and transferable artifacts, not a summary of
    Aims 1–3).
  - Do *not* repeat an Aim's motivation inside its Approach paragraph or Timeline bullet.
- **Zero intra-paragraph paraphrase & repetition-tells:**
  - Cut *"In other words, ..."*, *"That is to say, ..."*, *"As mentioned above, ..."*,
    *"As discussed earlier, ..."*, *"To reiterate, ..."*, and *"Once again, ..."*—if the
    first sentence was clear, the second is dead weight; if it wasn't, fix the first.
  - Cut duplicate explanations inside figures: figure labels hold crisp 3–6 word pointers;
    the caption states the visual takeaway once; the body text interprets it without
    transcribing the boxes word-for-word.
- **Precision per word:**
  - Target ~15–25 words per sentence; split clause-stacked >30-word sentences.
  - Delete stacked adjectives (*"robust, scalable, and efficient framework"*), filler
    lead-ins (*"In order to address this challenge, we propose to..."* → *"To eliminate X, I
    design..."*), and padded 3-item lists where 2 concrete items are sharper.

---

## 1. First-Page Primacy Checklist (Edit Page 1 Hardest)

Reviewers form a preliminary score on Page 1 and skim Pages 2–3 to confirm or overturn it.
By the bottom of Page 1, the reader MUST hold all five elements:
1. **Concrete Hook:** Quantified infra cost, realistic exploit scenario, or sharp system failure.
2. **Exact Gap / Broken Assumption:** What prior work missed and *the measurable cost* of that gap.
3. **One-Sentence Central Thesis:** Memorable, unifying principle across all thrusts.
4. **Parallel Aims/Thrusts Roadmap:** 2–3 crisp, non-dominoed thrusts visible at a glance.
5. **Momentum Proof:** 1–2 concrete preliminary results, prototypes, or publications proving execution.

---

## 2. Six Proposal-Specific Anti-Patterns to Fix

| Anti-Pattern | Weak Draft Example | Strong Proposal Fix |
|---|---|---|
| **1. Vague importance** | *"Securing LLM agents is critically important and has many applications."* | *"Because LLMs multiplex untrusted tool outputs and system prompts in one context stream, a single malicious email can trigger unauthorized API calls."* |
| **2. Method-as-aim** | *"Aim 2: Apply Fully Homomorphic Encryption to Transformer inference."* | *"Aim 2: Design an FHE-native attention architecture and non-linear-free regularizer that scales private inference to sequence generation within 2× of baseline accuracy loss."* |
| **3. Dominoed aims** | Aim 2 & 3 collapse completely if Aim 1's single hypothesis fails. | Make Aims 1–3 **parallel and independently valuable**; where Aim 2 consumes Aim 1's output, state an explicit fallback/decoupling boundary. |
| **4. Ambition without feasibility** | *"We will build a zero-overhead, side-channel-free confidential LLM cluster."* | *"Building on our preliminary GPU-TEE profiler (4–9% base overhead) and oblivious block-table prototype, Aim 1 bounds timing leakage to <1 bit/turn at <15% throughput cost."* |
| **5. Boilerplate Broader Impacts / Impact** | *"We will publish at top venues, release code, and mentor diverse students."* | *"We will release an open-source vLLM/SGLang isolation plugin and an adaptive AgentDojo-IFC benchmark suite, and integrate hands-on agent-security labs into [Named Course/Program]."* |
| **6. Hedged central thesis** | *"We will explore whether it might be possible to somewhat reduce overhead..."* | *"I will build X to enforce Y while bounding overhead to Z."* (Save calibrated hedging for Approach/Risks.) |

---

## 3. General & Academic AI-Tell Catalog (Strip on Pass B)

### Strip Completely
- **Em-dashes (`—` / `---`):** Recast with commas, colons, parentheses, or split into two crisp sentences.
- **AI filler vocabulary:** *delve, underscore, intricate, tapestry, testament, landscape (abstract), pivotal, showcase, foster, seamless, realm, leverage (as generic filler for "use"), multifaceted, holistic (when empty), paradigm-shifting (without specifying the old vs. new paradigm)*.
- **Formulaic openers:** *"In recent years, X has attracted increasing attention..."*, *"With the rapid development of..."*, *"Despite recent advances,..."*. Open directly with the technical bottleneck or concrete stakes.
- **Significance hype:** *"paves the way for"*, *"of paramount importance"*, *"sheds light on"*, *"bridges the gap"*, *"a crucial step toward"*, *"has the potential to revolutionize"*.
- **Empty intensifiers & vague hedging:** *"extensive/comprehensive/thorough experiments"*, *"a wide range of"*, *"numerous"*, *"various"*, *"somewhat"*, *"relatively"*, *"fairly"*. Replace with exact counts, datasets, baselines, or ranges.
- **Boilerplate emphasis:** *"It is worth noting that"*, *"It should be emphasized that"*, *"Notably,"*, *"Importantly,"*. Delete the prefix and let the claim stand.
- **Connective chains:** Avoid starting consecutive sentences with *Moreover / Furthermore / Additionally / In particular*.
- **Novelty padding:** *"novel"* more than once per section; *"to the best of our knowledge"*; *"for the first time"*. State concretely what prior work cannot do.
- **Citation dumping:** Never write *"Many works study private ML [3, 7, 9, 12, 15]."* Cite the 1–2 closest baselines and state *specifically* how each falls short.
- **Overlong clause-stacked sentences:** Split sentences past ~30–35 words or stacking 3+ subordinate clauses (`which`, `that`, `while`, `with`, `highlighting...`). Target one sharp claim per sentence.
- **Superficial `-ing` tails:** Cut tacked-on participial clauses that fake depth (*"..., highlighting the importance of..."*, *"..., enabling seamless scalability."*).

### Preserve & Deploy (Winning Proposal Craft)
- **Bold run-in lead-ins (`\paragraph{...}`):** Reviewers skim; visible structure (`\textbf{Problem.}`, `\textbf{Key Insight.}`, `\textbf{Evaluation.}`, `\textbf{Fallback.}`) earns reading time.
- **Confident active verbs:** *design, formalize, prove, construct, isolate, bound, evaluate, release* (not *look at, explore, try to*).
- **Concrete running example:** Carry one vivid workload or exploit consistently from Intro through Aims.
- **Explicit Research Questions:** 1–3 sharp questions at the start of the Plan anchor what each thrust resolves.
- **Attributed numbers & ranges:** Always pair numbers with metric, workload, and strongest competitor (*"cuts P99 tail latency by 33–75% over vLLM across three agentic traces"*).
- **Calibrated honesty in Risks/Approach:** Keep *"we hypothesize that"*, *"if X degrades accuracy beyond ε, we will..."* where genuinely uncertain.

---

## 4. Coherence Audit (Before Finalizing)

Verify zero contradictions across the full packet:
1. Preliminary results claimed in Intro match CV / publication list and do not accidentally make Aim 1 sound already finished.
2. Every Aim in the roadmap appears in the Timeline & Deliverables with concrete outputs.
3. Claims in the Google Impact/Leadership statements align with the Proposal (no duplicate paragraphs, no mismatched project scopes).
4. Target venues and open-source artifacts match the stated research track.
