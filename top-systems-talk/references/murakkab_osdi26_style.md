# Murakkab (OSDI '26) High-Level Conference Slide Style Blueprint

Distilled from all **76 slides** of **Chaudhry et al., *"Murakkab: Resource-Efficient Agentic Workflow Orchestration in Cloud Platforms"* (USENIX OSDI '26, MIT CSAIL & Microsoft Azure)**. This is the **default visual, annotation, and narrative blueprint** for `top-systems-talk`.

---

## 1. Core Philosophy: Airy High-Level Visuals + 60–70 Progressive Annotation Slides

A 15-minute conference talk is an **invitation to read the paper**, not a compressed wall of prose on `16:9` slides:

1. **First Principle — Get the Content 100% Right First:**
   - Every arrow direction, actor interaction, field/slot name, capability count, LoC figure, and benchmark comparison on screen **must match the paper's actual architecture, listings, and tables**.
   - **Never put premature benchmark numbers into Motivation slides.** Do *not* cite testbed-specific measurements (e.g., exact per-user GiB, cold-start seconds, or hardware VRAM totals) in the opening example or problem tradeoff. Keep Motivation conceptual and intuitive, saving testbed measurements for Evaluation.
2. **Add More Visual Annotations Across `60–70` Progressive Slides (`~16–20` Core Stages × `3–6` Beats Each):**
   - **It is completely okay—and actively preferred—for a 15-minute `.pptx` talk to have `60–70` slides (matching *Murakkab*'s 76 slides at `~11–13 s` per click)!**
   - **Why `60–70` annotated slides beat 16 static slides:** Putting 4 callout annotations on one static slide creates visual clutter; leaving a minimalist diagram bare with zero annotations forces attendees to guess where you are pointing. Expanding each clean stage across **3–6 progressive annotation slides** gives you *both*: **`~60–70%` open `#FFFFFF` white space** on every single frame **AND rich visual annotations** (dotted leader lines, color-coded highlight frames, icon callout boxes, red blocked-attack `×` arrows, focal dots + drop-lines on plots) that direct audience attention step by step.
3. **Every Slide Must Be 100% Natively Editable in PowerPoint (No Flattened Diagram PNGs!):**
   - **Never generate a slide diagram, callout box, or chart as a static raster PNG figure and drop it onto a slide.** Every single box, text run, arrow, dashed highlight border, dotted leader line, tag badge, icon, and chart element MUST be built from **native editable PowerPoint shapes, connectors, text boxes, and/or native charts** (`pptxgenjs` `addShape`/`addText`/`addChart`, or DrawingML vector shapes).
   - **Slide 2 Applications Hook:** Use **well-known, instantly recognizable company/brand/app icons** (e.g., `ChatGPT`, `Claude`, `Gemini`, `GitHub Copilot`, matching *Murakkab* P02's `Copilot / Claude / ChatGPT / Adobe` icons) built from crisp native vector shapes rather than generic abstract clip-art.
   - **Strictly Monotonic Builds ("Only Show More, Never Less"):** Within every progressive stage (workflow steps, entity stack, mechanism annotations, and progressive chart series), **elements must only accumulate (`step >= k`) and NEVER disappear (`step === k`)** between consecutive beats! Keeping earlier blocks and callout annotations anchored in non-overlapping positions makes it immediately obvious to the audience what is *new* on each click.
   - **Avoid Abbreviations and Jargon Acronyms:** Never use unexplained acronyms or clipped shorthand on slides (`RCE`, `TCB`, `RO`, `VRAM`, `TTFT`, `DIFC`, `IPC`, `kLoC`, `Fig.`, `sys`, `conns`, `init`). Spell ideas out in concise plain English (`engine exploits`, `trusted code`, `read-only`, `GPU memory`, `time-to-first-token`, `information-flow monitor`, `system prompt`, `startup`) so every attendee reads each slide effortlessly; keep only universal domain nouns and product names (`LLM`, `GPU`, `KV`, `CUDA`).
   - **Strict Terminology Consistency ("One Concept = One Locked Term"):** Lock one canonical term for every entity, data asset, and problem pillar (`Enforcement`, `Efficiency`, `Elasticity`) across the entire deck—never switch between synonyms (`users` vs. `tenants`/`clients`, `Cloud Operator` vs. `Cloud Platform`, `GPU memory` vs. `VRAM`) and never invoke a pillar/metric term in a tradeoff critique before introducing and defining it in the requirements and challenges.
   - **Causal Motivation Order & 2-over-1 Entity/Threat Triangle (`Example → Entities & Requirements → Threats → Challenges → Tradeoff`):** Keep the concrete running example alive in a clean **2-over-1 triangle of color-coded header-bar cards** (`User`, `Model Provider`, `Cloud Operator`, `2` canonical requirements each) paired with **directional red threat pills** pointing strictly between the actual attacker and victim; then crystallize the 3 named challenges (`Enforcement`, `Efficiency`, `Elasticity`) over the faded example; and *only then* evaluate today's deployment tradeoff directly against those exact 3 challenge terms (verified strictly against the paper's Table 1!).
   - **Exact `1 → 2 → 3` Pillar Mirroring & Sub-Problem Payoffs:** Present a 1-to-1 Challenge-to-Pillar **System Overview** reusing the exact challenge icons, unfold the **Design Deep-Dives** in the **EXACT same `1 → 2 → 3` order** (unfolding any 2-challenge pillar in matching `(1/2) → (2/2)` order with a green payoff banner tying back to each sub-problem), and mirror that exact `1 → 2 → 3` order in **Cross-Stack Synthesis** and **Summary**.
   - **Enclosing Enforcement Boundary vs. External Leak Targets:** Never point a blocked red `×` arrow *into* the Trusted Monitor (which reads backwards as *"cannot talk to Monitor"*). Draw the Monitor as a **soft green enclosing boundary** around confined processes, route blocked red leak arrows **outside** toward explicit external pills (`User / Outside`, `Provider / Outside`), and place crisp white-haloed red **`×`** badges dead on the green border. Split asymmetric bypass reasons into separate explicit red callouts.
   - **Concise & Precise Slide Text — Avoid Busy Slides:** Keep every on-screen text block razor-short, exact, and scannable (`3–8` words per callout/card, `10–20` words/slide median, `≥ 60%` open `#FFFFFF` whitespace). Never stuff multi-line prose explanations or duplicate small sub-text inside boxes, avoid competing frames/connectors on one slide, and split crowded beats across additional progressive slides so every single frame breathes effortlessly.
   - **Plain-English Numbered Steps (`1. → 2. → 3.`) & Zero Redundant Sub-Text:** Replace raw YAML/API syntax (`guard: []`, `donation: []`, `seal(cap, k)`) with plain-English conceptual labels, number every 3-beat mechanism cleanly (`1. → 2. → 3.`), omit duplicate small explanation paragraphs inside paired blocks, align paired left-slot → right-step cards straight horizontally 1-to-1, and drop heavy outer frames where open white space frames the actors more cleanly.
   - **Reviewer-Proof Scientific Precision:** Never conflate orthogonal evaluation axes in a punchline headline (separate *memory density* `N×` from *throughput parity* up to `K` workers), preserve exact paper qualifiers (`up to M×`), dynamically rescale Y-axes when subsetting hardware tiers, and keep `Summary` bullets ultra-concise (`~12–15` words each).
   - **Visual QA & Live Interactive Preview:** Validate with `scripts/office/validate.py`, convert native `.pptx` → SVGs via `$T svg Deck.pptx -o <out_dir>` (`scripts/pptx_to_svg.py -o <out_dir>` — never pass `<out_dir>/svg` to `-o`!), inspect edited frames via PyMuPDF `180 DPI` PNGs, and refresh the self-contained interactive HTML slide viewer (`<agent-embed>`) synced with `storyboard_notes.json`.

---

## 2. The 7 *Murakkab* Progressive Annotation Mechanics (`P01–P76`)

Use these exact visual annotation devices across the `60–70` slide arc:

1. **Step-by-Step Workflow Construction (`P04–P09`, 4–6 slides):**
   - Never drop a finished multi-actor diagram on screen in one click. Reveal the left input actor first → add the central engine → add the provider/shared state → add per-user mutable state with a short dotted annotation → complete the return response arrow with its secrecy/ownership annotation.
2. **Faded-Canvas (`~20%` Opacity) Progressive Question Callouts + Lockstep Bolded Subtitle (`P10–P13`, 4 slides):**
   - First fade the completed running example behind an `~80–82%` white veil (`veil_alpha ≈ 208`) with a neutral subtitle listing the 3 challenge dimensions (`Enforcement, efficiency, and elasticity challenges`).
   - Across the next 3 slides, **bold each matching keyword in the subtitle in lockstep** as one crisp `#EAEAEA` `#000000`-bordered question box (`3–5` words + monochrome icon) + a **dotted leader line** pointing to the exact faded diagram component pops onto the canvas.
3. **Color-Coded Highlight Frames + Outside Leader-Line Annotation Cards (`P15–P21`, `P41–P46`, 4–7 slides):**
   - Present a clean policy, architecture, or comparison first (`0` annotations).
   - Add one thin color-coded highlight frame (`Blue`, `Orange`, `Green`, or `Red`) per slide around the focal block/line, connected by a **dotted leader line** to a crisp outside annotation card explaining *what it guarantees* or *why it breaks*.
   - **Delayed Punchline Header (`P21`, `P27`, `P34`, `P44`, `P73`):** Keep the header neutral while building visual evidence; flip Line 2 to bold **`#E52521` Red** (problem takeaway) or **`#1CA01C` Green** (solution/result win) on the final annotation beat!
4. **Progressive Multi-Party Entity Stack + 3-Sided Red Distrust Annotations (`P29–P36`, 8–9 slides):**
   - Reveal the 3 entities one slide at a time (`Provider` → `Operator` → `Users`) → populate `2` short goal bullets per box → turn subtitle **`#E52521` Red** (`Exist in mutually distrusting silos...`) and pop **curved red dotted conflict arrows + red-bordered white annotation boxes** one by one on the right, top-right, and left of the stack!
   - Close Motivation with a centered **Red Problem Recap Bumper** (`P36`) followed by the centered **`We need:` Green/Blue Bumper** (`P37`).
5. **Challenge `?` Bridge → Mechanism Reveal + Attack/Invariant Callouts (`P38–P64`):**
   - Unveil the 2-column System Overview progressively (`Header only` → `Pillar 1 + blue italic maxim` → `+ Pillar 2 + blue italic maxim`, `P38–P40`).
   - Before non-obvious mechanisms, show a 1-slide **Challenge `?` gap** (`P42–P44`), then replace `?` with your component as the subtitle turns green/blue.
   - Annotate each mechanism across `4–5` slides: base components → highlight active boundary + leader-line callout → red `× BLOCKED` arrow showing what an attacker/untrusted scheduler *cannot* do → green verification/guarantee callout on the completed flow.
6. **Evaluation Question Bumper + Progressive Plot Series & Focal-Dot Callouts (`P65–P73`, 10–14 slides):**
   - Open Evaluation with a centered question bumper (`"How much ... does <System> unlock?"` with `#0B77C5` blue highlight, `P65`), followed by a 2-slide progressive `Experiment Setup` (`Workload + Testbed card` → `+ Baselines`, `P66–P67`).
   - Build each dual-plot canvas across **5–6 slides**: (1) Neutral title + empty axes; (2) Baseline bars/curve + red/grey bottleneck annotation; (3) `<System>` bars/curve + **black focal dot + vertical dashed drop-line + crisp boxed annotation** (e.g., `+2.5% P99 overhead`, `P53–P54`); (4) Remaining mode/workload bars + green highlight annotation; (5) **Title & subtitle transform into the blue/green headline quantitative takeaway (`P73`)!**
7. **Bullet-by-Bullet `Summary` (`P74–P76`, 3 slides):**
   - Pure `#FFFFFF` canvas (`<System>` / `Summary`), revealing Bullet 1 → Bullet 2 → Bullet 3 across 3 slides so the speaker lands each closing takeaway cleanly and ends inviting attendees to read the paper.

---

## 3. Pure-White Zero-Chrome Canvas & Two-Line Semantic Headers

- **Pure `#FFFFFF` Background on Every Slide:** Including Title, Bumpers, Content, and Summary.
- **Zero Chrome:** **No** top-right 6-stage progress bars, **no** uppercase section kickers, **no** persistent KPI sub-strips, **no** footer citation banners, and **no** dark-navy title/conclusion wrappers. Only a quiet `10–11 pt` bottom-right slide number (`x = 9.25"`, `y = 5.20"`), omitted on Slide 1.
- **Left-Aligned Two-Line Header (`x = 0.48"`, `y = 0.28"`, `w = 9.04"`):**
  - **Line 1 (`y = 0.28"`):** `26–28 pt` **Bold `#000000`** heading (`2–7` words; metric noun phrase highlighted in `#0B77C5` blue on final evaluation punchline slides).
  - **Line 2 (`y = 0.80"`):** `17–18.5 pt` **Bold semantic subtitle** (`#000000` neutral/setup, `#E52521` red problem/silos, `#0B77C5` bold italic blue design maxim, `#1CA01C` green synthesis/win).

---

## 4. Pastel Fill Palette & Vector Rendering Guardrails

### Pastel Diagram Fills (Paired with Crisp `1.6–2.2 px` `#000000` Borders)
- **User / Tenant State (`●`):** Soft Peach `#F2AE82` / `#FDEBD0` (badge `#E66101`)
- **Provider / Model State (`■`):** Sky Blue `#6ECFF6` / `#EBF5FB`, Deep Gate Blue `#165BAA` (badge `#0B77C5`)
- **Untrusted Engine / Worker:** Soft Lavender `#F3D6F3`
- **Trusted Monitor / TCB Layer:** Soft Mint Green `#C6E8C7`
- **Faded-Slide Question Callouts:** Crisp Light Grey `#EAEAEA` (`2.2 px` `#000000` border)
- **Annotation Callout Boxes:** White (`#FFFFFF`) or ultra-soft tint with crisp `1.8 px` semantic border (`#E52521` Red for blocked attacks/conflicts, `#0B77C5` Blue for invariants, `#1CA01C` Green for guarantees/wins) + dotted leader lines
- **Baseline Chart Series:** Neutral Grey `#8C8C8C` / `#777777`

### MuPDF SVG & macOS `Arial.ttf` Rendering Rules
1. **MuPDF ignores `stroke-dasharray` and SVG `<marker>`:** Always emit explicit segmented `<line>` / `<circle>` primitives (`dashed_line`, `dotted_line`, `dotted_quad_arrow`) and explicit `<polygon>` stealth arrowheads (`arrowhead`).
2. **macOS `Arial.ttf` lacks `✓` (`\u2713`), `□` (`\u25a1`), `①..⑤`, `∅`, `❏`:** Always draw checkmarks (`svg_check` polyline), hollow squares, locks, keys, GPUs, and icons as SVG vector paths.
