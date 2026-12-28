# Systems & Security Precision, Structural Mirroring & Figure Rules

Adapted directly from battle-tested `top-systems-talk` production rules (distilled across
39 refinement rounds of systems/security conference talks) to PhD fellowship proposals.
These rules prevent the exact factual, structural, and diagram mistakes that cause senior
OSDI/SOSP/IEEE S&P/USENIX Security panelists to downgrade otherwise strong applications.

---

## 1. Source Verification & Reviewer-Proof Claim Precision

1. **Verify every claim line-by-line against primary sources (newest first):**
   - Check code, `.tex` result macros/tables, and published PDFs directly—never trust memory
     or stale abstracts.
   - Score baseline comparisons strictly against the paper's actual table. Never grant a
     baseline a `✓` or claim a weakness by intuition.
   - Purge internal `todo:` notes and unrun placeholders before any review pass.
2. **Never conflate orthogonal metrics in a headline claim:**
   - *Wrong:* `"Achieves 4× isolated worker density while matching shared-engine throughput."`
     (Implies throughput parity holds at 4× density when it actually holds up to `K` workers.)
   - *Right:* `"Achieves up to 4× memory density over per-user isolation and matches shared-engine throughput up to K concurrent workers."`
3. **Preserve exact qualifiers and causal mechanisms:**
   - Keep **`up to M×`** (never bare `M×`) when single-worker/small-batch runs match
     baseline (`1.0×`) and multi-tenant/large-scale runs peak at `M×`.
   - State the exact causal mechanism supported by profiling/evaluation rather than guessing
     a plausible-sounding explanation.
4. **Global purge on scope changes:**
   - Whenever you drop a hardware tier, model family, or baseline during tightening, run a
     `grep` across every `.tex` file (main proposal + companion Impact/Leadership essays) to
     confirm zero stale derived numbers or orphaned references remain.
5. **Log deliberate simplifications:**
   - Whenever a 2–3 page fellowship summary simplifies a multi-process subsystem or rounds
     a benchmark figure relative to the underlying paper, record it in a short
     `Simplifications` note in your working log so you never over-claim in prose or interviews.

---

## 2. Causal Motivation Order & Define-Before-Use

Never critique a baseline deployment or prior defense using a challenge pillar
(`Enforcement`, `Efficiency`, `Elasticity`) before defining every party's requirements and
threats on the running example.

1. **Follow strict causal order on Page 1:**
   1. **Concrete running example** (e.g., multi-tenant medical LLM inference or email-handling
      coding agent)—**zero premature testbed benchmark numbers** (no per-user GiB or
      cold-start seconds before Preliminary Results / Evaluation).
   2. **Participating entities & locked canonical requirements** (at most 2 sharp
      requirements per actor, e.g., *User*: prompt privacy + low latency; *Model Provider*:
      weight/prompt secrecy + authorized use; *Cloud Operator*: GPU utilization + elasticity).
   3. **Accurate directional threats** between exact attacker–victim pairs (`Users ↺ Users`
      cache side channels, `Users → Provider` weight/prompt extraction, `Cloud → Users`
      snooping, `Untrusted Tool → Agent` indirect prompt injection). Never mis-link a threat
      between the wrong two parties.
   4. **Three named challenges** derived directly from those threats/requirements.
   5. **Baseline tradeoff scored strictly against those exact 3 terms** → **Unifying Thesis**.
2. **Concrete instance before general abstraction:**
   - Walk one concrete execution trace or attack in 2–3 crisp sentences before introducing
     formal notation (`tag slots`, `non-interference lattice`, `capability sealing`).

---

## 3. Strict Terminology Consistency, Concise Zero-Repetition Text & `1 → 2 → 3` Mirroring

Panelists skim 2–3 page proposals rapidly; synonym drift, bloated restatements, or
changing pillar order breaks their mental model and wastes scarce page budget.

1. **Lock one canonical term per concept (zero synonym drift):**
   - Pick ONE term per actor (`User`, `Model Provider`, `Cloud Operator`), asset, metric,
     and challenge pillar (`1. Enforcement`, `2. Efficiency`, `3. Elasticity`) in
     `proposal-project.toml` (`[vocabulary]`) and reuse those **exact** terms verbatim
     across prose, figures, captions, timeline, and companion essays. Never drift across
     synonyms (`users`/`tenants`/`clients`, `GPU memory`/`VRAM`, `Model Provider`/casual
     `"we"`).
2. **Concise & precise text without any repetitions:**
   - Every sentence, bullet, caption, and figure label must add **net-new information**—never
     restate the same claim in two consecutive sentences, across Intro → Aims → Conclusion,
     between body text and figure boxes/captions, or between the Proposal and Impact
     Statement.
   - Cut filler phrasing, redundant sub-text inside figure cards, *"In other words..."* /
     *"As mentioned above..."* echoes, and heavy wrapper frames so both prose and figures
     stay tight, exact, and effortless to scan.
3. **Unfold every section in the EXACT same `1 → 2 → 3` order:**
   - Overview/Roadmap (`1 → 2 → 3`) → Aim 1, Aim 2, Aim 3 (`1 → 2 → 3`) → Overview Figure
     annotations (`1 → 2 → 3`) → Timeline & Deliverables (`1 → 2 → 3`) → Summary / Impact
     callback (`1 → 2 → 3`).
   - Never introduce `(Enforcement, Efficiency, Elasticity)` on Page 1 and then present
     `Enforcement → Elasticity → Efficiency` on Page 2.
3. **Immediate `(1/2) → (2/2)` sub-problem unfolding:**
   - When an Aim solves two distinct sub-problems (e.g., *1. Authorized access only* and
     *2. Bounded user policy*), name both upfront in one sentence and resolve them in
     matching order with an explicit payoff echoing each sub-problem.
4. **No avoidable abbreviations; introduce compound actors once → natural short noun thereafter:**
   - Broad CS fellowship panels (NSF CISE, Google, Apple, MSR, Nebius) mix systems,
     security, ML, and theory readers. Do **not** introduce avoidable acronyms (`RCE`, `TCB`,
     `RO`, `VRAM`, `TTFT`, `TPOT`, `IFC`, `DIFC`, `VMM`, `IPC`, `kLoC`, `MPS`, `MIG`) or
     coin actor abbreviations (`MP`, `CO`); write crisp plain words (`engine exploits`,
     `trusted computing base`, `read-only`, `GPU memory`, `time to first token`,
     `information-flow control`, `virtual memory management`) instead.
   - For compound actor names, introduce the full term once with its short noun—e.g.,
     **model provider (provider)** and **cloud operator (operator)**—and use **provider**
     and **operator** consistently in all following text.
   - Reserve bare acronyms strictly for universally known terms (`LLM`, `GPU`, `CPU`, `KV`,
     `FHE`, `TEE`, `API`, `OS`).
   - **Common words and phrases; explain any uncommon term explicitly; keep Motivation high-level:**
     Avoid niche sub-field jargon (e.g., prefer `token`, `handle`, `required provider
     approval`, `remove secrecy tags`, `invalidated on first use` over `capability`,
     `integrity-floor exclusion`, `declassify`, `atomic revocation`). Whenever an uncommon
     term is unavoidable, explain it explicitly in plain English on first use. In
     Motivation and Challenges, state each problem in common, high-level language (*what
     fails* and *what guarantee is needed*) without prematurely invoking low-level
     mechanisms (such as *attestation* or specific protocol primitives); introduce
     mechanisms only when presenting the solution in the Aims.

---

## 4. Truthful Proposal Figures (Especially Security & Architecture Diagrams)

A single clean Page-1 or Page-2 figure dramatically increases comprehension—but a buggy
diagram destroys credibility with systems and security reviewers.

### A. Enclosing Enforcement Boundary Rule (Security Diagrams)
- **Never draw a blocked red `×` arrow pointing *into* the Trusted Monitor / Enclave /
  Reference Monitor.** Readers interpret that backwards as *"the process cannot talk to the
  Monitor"*.
- **Draw the Monitor / Enclave as a soft green enclosing boundary** (`#F1F9F1` fill,
  `#1B7A2B` border) around confined components (`Policy Gate`, `Worker Engine`, `Sandboxed
  Agent`), with its name banner along the bottom edge.
- **Route blocked red dashed arrows trying to ESCAPE OUTSIDE** toward explicit neutral
  external target pills (`Provider / Outside`, `User / Outside`, `External Network / Sink`),
  intercepted dead on the green perimeter by white-haloed red `×` badges.
- **Split asymmetric bypass reasons into separate explicit red callouts** (never one vague
  `"Cannot bypass Gate"` label; e.g., separately label *"User lacks provider integrity"* vs.
  *"Engine owns no tags; cannot declassify secrets"*).

### B. "Draw the Thing, Not Grey Boxes" & Zero Cryptic Syntax
- Avoid generic grey rectangles stuffed with 25-word sentences. Draw the actual physical or
  logical behavior:
  - *Memory / Capacity:* proportional `64 GiB` GPU memory bar overflowing under naive
    per-user isolation vs. packing `1` shared read-only weight copy + isolated user slices.
  - *Latency / Overhead:* proportional bars making a `15×` cold-start or FHE bootstrapping
    bottleneck felt instantly.
  - *Information Flow / Isolation:* tagged packets (`●`, `■`) moving along pipes through a
    Gate checkpoint, sealed handles, or dual-LLM control vs. data lanes.
- **Plain-English numbered steps (`1. → 2. → 3.`):** Replace raw code/YAML syntax
  (`guard: []`, `donation: []`, `seal(cap, k)`) with crisp plain-English conceptual labels
  (`1. Provider seals handles (1-use lock)`, `2. User binds slot once`).
- **No picture claims anything false:** Every arrow, boundary, and state drawn must exist
  in the real architecture (zero forbidden shortcuts bypassing a Gate or Page Manager).
- **Locked semantic palette + greyscale safety:** Assign one fixed meaning per color across
  all figures (e.g., Blue = Provider/Weights `■`, Amber = User/Prompts `●`, Green = Trusted
  Monitor/Boundary, Red = Blocked attack/Overflow `×`, Grey = Baselines/Context). Ensure
  every color meaning is reinforced by a symbol or text label so printed greyscale PDFs
  remain 100% legible.
- **Vector PDFs, clean typography:** Export figures as vector PDF/SVG (never blurry low-DPI
  screenshots), keep figure labels ≥ `8.5–9 pt` at printed scale, align paired rows
  horizontally 1-to-1, and drop heavy unnecessary outer wrapper boxes.

---

### C. Corpus Visual Devices & Preliminary-Results Plot Rules (from *Murakkab*, *LithOS*, *vLLM*, *IsolateGPT*)
- **Answer-First / Bookend Framing:** Deliver the central thesis + numbered `1 → 2 → 3`
  pillars + momentum summary on Page 1, and bookend the Conclusion / Timeline by echoing
  those exact `1 → 2 → 3` pillars.
- **Design-Space Comparison Matrix:** When space permits a compact 4-column table, score
  prior paradigms vs. your proposed system directly against your exact `[1] [2] [3]`
  challenge names (verified strictly against primary comparison tables!).
- **Preliminary-Results Charts (On-Chart Callouts & Baseline De-Emphasis):**
  - Never paste tiny-font raw paper screenshots. Export clean vector plots with legible
    labels (`≥ 8.5–9 pt` printed).
  - Render all baseline series in **muted slate grey (`#64748B` / `#8C8C8C`)** and your
    proposed system in **primary blue (`#1B5E9A` / `#2563EB`)**.
  - Add a **high-contrast on-chart callout badge** (`up to 4× density`, `+2.5% P99`) near
    the focal point/bar, and **rescale the Y-axis dynamically** whenever subsetting a
    hardware tier so focal bars occupy ~75–80% of chart height.

---

## 5. Rendered-PDF Visual Inspection & Versioned Feedback Protocol

1. **Always visually inspect compiled pages:**
   ```bash
   P=~/.gemini/config/skills/fellowship-proposal/scripts/proposal
   $P inspect proposal.tex --pdf proposal.pdf
   ```
   Read every `<out>/inspect/proposal/page-N.png` via `read_file` to audit:
   - Scannability on Page 1 (hook, thesis box, roadmap, figure legible in 5 seconds),
   - No dense 20-line unbroken text walls,
   - Zero figure/margin overlaps, clipped arrows, or 1-word orphan lines,
   - Exact page limit compliance (body ending cleanly on Page 2 or Page 3 with balanced
     whitespace, never spilling 3 lines onto an extra page).
2. **Versioned feedback rounds:**
   - Snapshot *before* editing: `$P archive --label "before-round-N"`.
   - Convert advisor/user feedback into numbered items, preserve exact requested terms
     verbatim, apply general complaints proposal-wide, run `$P grep-stale <term>` when
     purging dropped tiers/baselines, and report back item-by-item (`done`, `done
     differently + why`, `decision needed`).
