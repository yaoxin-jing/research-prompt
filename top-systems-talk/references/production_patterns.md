# Distilled Production Patterns (66-Slide 15-Minute Systems & Security Talk)

Hard-won architectural, visual, and scientific-precision lessons distilled across **39 real iterative refinement rounds** of building a **66-slide, 100% natively editable PowerPoint conference talk** (`0` embedded PNGs, `~1,840` spoken words / `~13.5` min spoken) in the *Murakkab* OSDI '26 style. Apply these rules on every future systems and security conference deck.

---

## 1. Causal Motivation Order & 2-over-1 Entity/Threat Triangle

Never critique a baseline deployment option using a challenge pillar (`Enforcement`, `Efficiency`, `Elasticity`) before defining every party's requirements and threats on the running example.

1. **Follow strict causal order:**
   - `Running Example` (`S04–S08`) → `Entities & Locked Canonical Requirements on That Same Example` (`S09–S13`) → `Directional Threats Between Entities` (`S14–S16`) → `Faded Example + Three Named Challenges` (`S17–S20`) → `Today's Deployment Tradeoff Scored Strictly Against Those 3 Challenges` (`S21–S25`) → `"We need:"` (`S26`).
2. **Use a 2-over-1 triangle of color-coded header-bar entity cards (not a cramped vertical stack):**
   - Place the two top actors side-by-side (`User` top-left, `Provider` top-right) and the shared infrastructure actor centered below (`Cloud Operator` bottom-center).
   - Keep **at most 2 short canonical requirements per card** (e.g., `User data privacy`, `Fast latency & low cost`; `Asset & prompt secrecy`, `Authorized users only`; `Hardware efficiency`, `Elasticity`).
   - Add **non-redundant directional red threat pills** pointing accurately between the exact attacker and victim (`Users ↺ Users` cache side channels, `Users → Provider` extraction, `Provider → Users` data harvesting, `Cloud → Users` snooping, `Cloud → Provider` theft / mis-assignment). Never mis-link a threat between the wrong two parties!
3. **Verify every baseline tradeoff score against the paper's exact comparison table:**
   - Never assume a baseline gets a green `✓` by intuition. If the paper's Table 1 shows *neither* shared workers nor per-user isolated workers support safe elastic warm pooling, score **both** cards accurately as breaking Elasticity.

---

## 2. Strict `1 → 2 → 3` Pillar Mirroring (Overview → Deep Dives → Synthesis → Summary)

Audiences lose their place whenever a deck changes the order of its contributions mid-talk.

1. **1-to-1 Challenge-to-Pillar Overview (`S27–S29`):**
   - Display one column per core challenge (`✓ 1. Enforcement`, `✓ 2. Efficiency`, `✓ 3. Elasticity`), reusing the **exact challenge icons and canonical names** introduced on the faded-example Challenges slides.
   - Reveal pillars strictly monotonically (`1` → `1+2` → `1+2+3`).
2. **Unfold Deep Dives in the EXACT same `1 → 2 → 3` order (`S30–S47`):**
   - Never show `Enforcement, Efficiency, Elasticity` on Overview and then present `Enforcement → Elasticity → Efficiency` in the Deep Dives.
3. **Sub-problem framing & immediate `(1/2) → (2/2)` unfolding (`S39–S47`):**
   - When a pillar addresses two distinct security sub-problems, open with **one crisp Two-Challenges slide** (`S39`) showing the exact participating actors and two short callouts (`1. Authorized access only`, `2. Bounded user policy`), then immediately solve them in matching **`(1/2) → (2/2)`** order (`S40–S43`, `S44–S47`).
   - Close the final beat of each sub-problem with a **green punchline subtitle and green checkmark takeaway pill** (`✓ User sets policy — provider secrecy intact!`) echoing the exact challenge it just solved.
4. **Mirror the exact `1 → 2 → 3` order in Synthesis (`S48–S49`) and Summary (`S64–S66`):**
   - Synthesis stacks `(1) Enforcement`, `(2) Efficiency`, `(3) Elasticity` over the `Trusted Information-Flow Monitor` and connects each entity back to its exact canonical requirement.
   - Summary Bullet 2 lists the three mechanisms in the exact same `1 → 2 → 3` order.

---

## 3. Enclosing Enforcement Boundary vs. External Leak Targets (Security Diagram Rule)

A classic systems-security diagram bug is placing `Trusted Monitor` / `Hypervisor` at the bottom and drawing a red `×` arrow from an untrusted component pointing straight *into* the Monitor. Audiences read that as *"process cannot talk to Monitor"* — completely backwards!

1. **Draw the Monitor / Enforcer as a soft green enclosing boundary around all confined processes (`S30–S34`):**
   - Place the confined actors (`User`, `Policy Gate`, `Worker Engine`) inside a soft green rounded perimeter (`#F1F9F1`, dark-green border `#1B7A2B`) with the **`Trusted Information-Flow Monitor`** banner along its bottom edge.
2. **Draw blocked leaks trying to ESCAPE OUTSIDE the boundary toward explicit external targets:**
   - Route each blocked red dashed arrow **out of the process, through the Monitor perimeter, toward an explicit neutral outside target pill** (`Provider / Outside`, `User / Outside`).
   - Place a crisp **white-haloed red `×` circle right on the green Monitor border line** so the audience sees in 0.5 seconds: *"The Monitor blocks this arrow from crossing out!"*
3. **Split asymmetric bypass reasons into separate explicit red callouts:**
   - Never merge two different enforcement rules into one generic `"Cannot bypass Gate"` label. Explicitly state *both* sides:
     - `× User cannot call Engine directly` (`User lacks provider integrity`)
     - `× Engine cannot reply/leak directly` (`Owns none — cannot strip secrecy tags`)

---

## 4. Concise & Precise Text, Numbered Steps (`1. → 2. → 3.`) & Zero Busy Clutter

0. **Concise & precise text on every slide — never make a slide look busy:**
   - Every label, callout, and bullet must carry maximum signal in minimum words (`3–8` words per callout/card, `10–20` words/slide median, `≥ 60%` open `#FFFFFF` whitespace).
   - Ruthlessly cut filler phrasing, duplicate sub-text inside boxes, heavy outer wrapper rectangles, and competing callouts; whenever a frame feels visually busy, tighten the text or split the step onto an extra progressive slide and keep full sentences in speaker notes.
1. **Replace cryptic code/YAML/API syntax with plain-English conceptual labels:**
   - Never force a live conference audience to parse raw listing syntax (`provider: bound (guard: [])`, `donation: []`, `seal(cap, k)`) on a main slide. Translate into crisp plain English (`Provider slot: locked`, `User slot: guarded (bind once)`, `Binding rules: locked by provider`, `1. Provider seals handles (1-use lock)`).
2. **Number every multi-beat mechanism explicitly (`1. → 2. → 3.`):**
   - Every 3-beat mechanism sequence should label its progressive annotations `1.`, `2.`, `3.` so the audience tracks the exact causal story.
3. **Eliminate duplicate small explanation paragraphs inside visual blocks (`S40–S49`):**
   - When a slide pairs left slots with right step cards (or middle actor cards with step pills), keep **one crisp, self-contained single-line bold statement per block** and move multi-sentence prose to speaker notes.
   - Align paired slot-to-step rows **straight horizontally 1-to-1** (`y1, y2, y3` identical on left and right) with horizontal dotted connectors instead of crooked diagonal arrows.
   - Drop heavy outer black rectangles around diagrams when pure `#FFFFFF` space frames the actors more cleanly (`S39–S43`).
4. **Match actor coordinates pixel-for-pixel across Challenge → Solution joins:**
   - Reuse identical `(x, y, w, h)` actor coordinates from the Challenge slide (`S39`) into its Solution slides (`S40–S43`) so the audience sees locks, keys, and step pills attach directly onto the same actors.
5. **Keep actor names minimal, canonical, and consistent:**
   - Avoid adding internal helper suffixes (`User Proxy`) on high-level flow slides when `User` is clearer. Never write casual pronouns like `"we"` in a challenge subtitle when a specific actor (`Model Provider`) performs the action.

---

## 5. Reviewer-Proof Scientific Claim Precision & Honest Evaluation Charts

1. **Never conflate orthogonal metrics in a punchline headline (`S57`):**
   - If memory density reaches `N×` isolated workers while throughput matches the Shared baseline up to `K` workers, **NEVER write** `"N× isolated workers while matching shared throughput"`. Separate the two claims cleanly: `"N× memory density; matches throughput up to K workers"`.
2. **Preserve exact paper qualifiers and mechanisms (`S56`):**
   - Write **`up to M×`** (not bare `M×`) when single-worker matches baseline (`1.0×`) and multi-worker peaks at `M×`.
   - Use the paper's exact causal mechanism verbatim from the Evaluation text instead of guessing alternative hardware/algorithmic wording.
3. **Rescale chart axes dynamically when subsetting hardware:**
   - If a hardware tier is removed from an evaluation plot, always rescale the Y-axis so the remaining focal bars fill `~75–80%` of the chart cleanly instead of sitting compressed near the bottom.
   - Purge all derived metrics from the removed tier across **every** slide (`Setup`, `Eval`, `Summary`) and `storyboard.md` with a `grep` verification pass.
4. **Keep `Summary` (`S64–S66`) ultra-concise (`~12–15` words/bullet):**
   - Three crisp scannable punchlines (Problem tradeoff → 3 mechanisms in exact `1 → 2 → 3` order → verified headline numbers + paper invite), not 25-word multi-line sentences.

---

## 6. Live Interactive Slide Preview Workflow

Every iterative refinement round benefits from an instant click-through preview right inside the IDE:

1. **Convert native `.pptx` → clean vector SVGs:**
   ```bash
   $T svg Deck.pptx -o qa/inspect/Deck_native
   # or directly: python ~/.gemini/config/skills/top-systems-talk/scripts/pptx_to_svg.py Deck.pptx -o qa/inspect/Deck_native
   ```
   > **Pitfall:** `pptx_to_svg.py -o <dir>` automatically creates `<dir>/svg/slide_NN.svg`. Never pass `<dir>/svg` to `-o`, or it nests `<dir>/svg/svg/` and leaves stale SVGs in `<dir>/svg/`.
2. **Embed SVGs + `storyboard_notes.json` into a self-contained HTML viewer:**
   - Note `talk speech --export-notes` keys entries by string slide index (`notes_data[str(idx)]['text']`, `'beat'`, `'words'`, `'start_s'`, `'end_s'`).
   - Write the interactive viewer HTML (`deck_slides_preview.html`) with keyboard navigation, thumbnail grid, and synced speaker notes, mirror it locally (`Deck_Preview.html`), and embed via `<agent-embed src="file:///..."></agent-embed>`.
3. **Still inspect rendered PNGs of every edited slide via `read_file`:**
   - Always render edited slides to `180 DPI` PNG via PyMuPDF and inspect every frame for 1-word wraps, corner touches, and visual balance before publishing a revision.
