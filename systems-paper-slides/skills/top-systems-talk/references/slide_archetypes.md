# Slide Archetypes & Coordinate Blueprints (`LAYOUT_16x9`: `10.0" × 5.625"`)

Standardized `16:9` coordinate blueprints modeled on **Murakkab (USENIX OSDI '26, MIT CSAIL & Microsoft Azure — 76 slides)**. Every blueprint pairs **high-level clarity (`10–20` words/slide median, `~60–70%` open `#FFFFFF` white space)** with **rich progressive visual annotations across `60–70` slides (`3–6` annotation beats per visual stage)**—guiding the audience's eye beat-by-beat with dotted leader lines, color-coded highlight frames, icon callouts, red blocked-attack badges, and focal-dot plot annotations.

Read [murakkab_osdi26_style.md](murakkab_osdi26_style.md) alongside this file for the 7 *Murakkab* progressive annotation mechanics, colour coding, and `60–70` slide pacing rules.

---

## Global Grid & Minimalist Two-Line Header (`y = 0.0" – 1.22"`)

Keep the canvas pure `#FFFFFF` with **zero top-right progress bars, zero section kickers, zero sub-strip trackers, and zero footer banners**:

- **Title Line 1 (`x = 0.48"`, `y = 0.28"`, `w = 9.04"`, `h = 0.50"`):**
  - `26–28 pt` **Bold `#000000`** (`Arial`), left-aligned, single line (`2–7` words), no trailing period.
  - On Evaluation result slides, highlight the metric noun phrase in **`#0B77C5` Blue**.
- **Semantic Subtitle Line 2 (`x = 0.48"`, `y = 0.80"`, `w = 9.04"`, `h = 0.38"`):**
  - `17–18.5 pt` **Bold** (`Arial`), left-aligned, single line (`6–13` words):
    - `#000000` (Black): neutral setup / overview / `Summary`
    - `#E52521` (Red): problem tensions, siloed distrust, broken baselines
    - `#0B77C5` (Blue, **Bold Italic**): core design principle on mechanism slides
    - `#1CA01C` (Green): cross-stack synthesis & quantitative evaluation takeaways
- **Main Visual Stage (`x = 0.45"`, `y = 1.32"`, `w = 9.10"`, `h = 3.68"`):**
  - **100% natively editable PowerPoint shapes, connectors, text boxes, and charts** (never a flattened PNG diagram!) with `≥ 55–65%` open `#FFFFFF` space.
- **Quiet Slide Number (`x = 9.25"`, `y = 5.20"`, `w = 0.45"`, `h = 0.28"`):**
  - `11 pt` `#222222`, right-aligned on `MURAKKAB_WHITE` master (omitted on Slide 1).

---

## 12 Canonical High-Level Slide Archetypes

### 1. Minimalist Pure-White Title Slide (Slide 1)
- Pure `#FFFFFF` canvas, `MURAKKAB_TITLE` master (no slide number).
- Left-aligned paper title (`x = 0.58"`, `y = 0.78"`, `w = 8.95"`, `h = 2.25"`): System name `36 pt` regular `#000000` on line 1, full subtitle `30–31 pt` regular `#000000` below.
- Centered authors (`18 pt` bold `#000000`) and affiliation / venue (`14 pt` `#555555`) at `x = 1.00"`, `y = 3.40"`, `w = 8.00"`.

### 2. Real-World Applications Hook (Slide 2)
- Centered headline (`x = 0.60"`, `y = 1.38"`, `w = 8.80"`, `h = 0.72"`): `30 pt` regular `#000000` (`"Cloud LLM inference is everywhere..."`).
- Horizontal strip of **4 floating flat application icons** (`x = 0.55"`, `y = 2.38"`, `w = 8.90"`, `h = 1.68"`) showing *where* the domain is applied in the real world (e.g., `Code Generation`, `Financial Services`, `Legal Consultation`, `Medical Consultation`)—never low-level engine logos.

### 3. Centered Core-Tension Statement Bumper (Slide 3)
- Centered 2-line statement (`x = 0.35"`, `y = 1.95"`, `w = 9.30"`, `h = 1.65"`, `23.5–25 pt`, `lineSpacingMultiple: 1.32`):
  - Highlights the core interacting assets in **`#0B77C5` Bold Blue** and the fundamental conflict in **`#E52521` Bold Red**.
  - **Never repeats Slide 1's paper title**; gives the attendee the single key tension of the talk.

### 4. Airy Running-Example Workflow (Slide 4)
- 2-line black header (`Example: <Concrete scenario>` / `<1-line action description>`).
- Stage (`960 × 360` vector diagram): `User` on the left sending input (`→`) and receiving output (`←`) with persistent user tag (`●`), central `Engine (Cloud Operator GPUs)` holding shared provider state (`■`) + private user state (`●`), and `Model Provider` on the right supplying proprietary model/prompt (`■`).
- **Zero premature benchmark numbers** (no per-user GiB or cold-start seconds in Motivation).

### 5. Faded Example + Three Hard Questions (Slide 5)
- Keeps the **exact Slide 4 diagram** faded behind an `80–82%` white veil (`veil_alpha = 208`).
- Overlays **3 crisp `#EAEAEA` `#000000`-bordered question boxes** (`w ≈ 360 px`, `h ≈ 78 px`, `19.5 pt` bold `#000000` + monochrome icon, `3–5` words each) matching `§1`'s exact numbered challenges (`Efficiency`, `Enforcement`, `Elasticity`).

### 6. 2-over-1 Entity & Directional Threat Triangle (Part 1, `S09–S16`)
- Replaces a cramped vertical stack with a clean **2-over-1 triangle of color-coded header-bar cards** (`User` top-left peach, `Model Provider` top-right blue, `Cloud Operator` bottom-center slate), keeping the concrete running example alive (`Doctor (User)`).
- Progressively reveals the 3 cards → populates **2 locked canonical requirements per card** → flips subtitle to **`#E52521` Red** and adds **non-redundant directional red threat pills** (`Users ↺ Users`, `Users → Provider`, `Provider → Users`, `Cloud → Users`, `Cloud → Provider`) pointing strictly between the real attacker and victim.

### 7. Two-Card Conceptual Tradeoff (Part 2, `S21–S25` — AFTER Challenges!)
- Header Line 2 flips to **`#E52521` Red** on the final beat (`"Neither shared engines nor per-user replicas work in the cloud..."`).
- Two airy side-by-side `#FFFFFF` cards (`w = 390 px`, `h = 296 px`) reusing persistent native `●`/`■` tags and scoring each baseline **strictly against the paper's Table 1 and the exact 3 challenge terms** just defined (`Enforcement`, `Efficiency`, `Elasticity`), with zero premature GiB numbers.

### 8. Centered `"We need:"` Transition Bumper (`S26`)
- Centered 3-line block (`x = 0.50"`, `y = 1.72"`, `w = 9.00"`, `h = 2.15"`, `28 pt` bold):
  - Line 1 (`#000000`): `We need:`
  - Line 2 (`#1CA01C` Green): All 3 canonical pillars together (`Enforcement, Efficiency, and Elasticity together`)
  - Line 3 (`#0B77C5` Blue): Deployability constraint (`without trusting or rewriting inference engines`)

### 9. 3-Pillar 1-to-1 System Overview (`S27–S29`)
- Three progressive columns mapped **1-to-1 to the 3 challenges** (`✓ 1. Enforcement`, `✓ 2. Efficiency`, `✓ 3. Elasticity`), reusing the **exact challenge icons** from Part 2 (`Shield`, `GPU`, `Lock`).
- Reveals one pillar per slide monotonically (`1` → `1+2` → `1+2+3`), each paired with a crisp 2-line **`#0B77C5` bold italic blue design maxim** below the column.

### 10. Progressive Mechanism Stages (`1 → 2 → 3` Order) & Synthesis Callback (`S30–S49`)
- **Enclosing Monitor Boundary (`S30–S34`):** Soft green Monitor perimeter enclosing all confined actors (`User`, `Policy Gate`, `Engine`); blocked red leak arrows try to **escape outside** to explicit external target pills (`Provider / Outside`, `User / Outside`), intercepted dead on the green border by white-haloed red **`×`** circles. Split asymmetric bypass reasons into separate red callouts.
- **Frameless Pixel-Continuous Challenge → Solution (`S39 → S40–S43`):** Open multi-challenge pillars with a clean 3-actor Two-Challenges slide (`S39`), then keep the **exact same `(x, y, w, h)` actor coordinates** on Solution `(1/2)` (`S40–S43`), attaching `1. → 2. → 3.` single-line numbered step pills directly onto the actors with zero heavy outer frame box.
- **Horizontal 1-to-1 Policy-to-Step Cards (`S44–S47`):** Left card shows 3 plain-English conceptual slots (`Provider slot: locked`, `User slot: guarded (bind once)`, `Binding rules: locked by provider`) aligned **straight horizontally 1-to-1** to 3 clean single-line right step cards (`1. → 2. → 3.`, zero redundant small sub-text!), closing Beat 4 with a green punchline subtitle + bottom green **`✓`** payoff banner answering Problem 2.
- **Uniform Cross-Stack Synthesis Callback (`S48–S49`):** Left brings back the 3 entity cards (`Users`, `Model Provider`, `Cloud Operator`); right shows a uniform 4-layer stack (`1. Enforcement`, `2. Efficiency`, `3. Elasticity`, `Trusted Information-Flow Monitor`) with zero redundant grey sub-text; S49 pops 3 single-line green canonical outcome pills matching Slide 13 verbatim.

### 11. Plain-White `Experiment Setup` & Reviewer-Proof Native Dual Plots (`S50–S63`)
- **Question Bumper (`S50`) & `Experiment Setup` (`S51–S52`):** Centered evaluation question → progressive 2-slide setup (`Workloads & Models` + native `Testbed & Engine Stack` card → `+ Baselines` with bold-underlined baseline names).
- **Progressive Native Dual Plots (`S53–S63`):** Built 100% from native editable PowerPoint shapes (axes, gridlines, proportional bars/curves, markers, focal dots, callouts — zero flat PNGs!). Reveal one series per slide; rescale Y-axes cleanly whenever hardware tiers change; flip the final beat header to Blue + Green with a **reviewer-proof, non-conflated headline** separating memory density from throughput parity (`N× density; matches throughput up to K workers`) and exact paper qualifiers (`up to M×`).

### 12. Ultra-Concise Pure-White 3-Bullet `Summary` (`S64–S66` — Stays Up for Q&A)
- Header: `<System>` (`27 pt` bold `#000000`) + `Summary` (`17.5 pt` bold `#000000`).
- Reveals 1 crisp bullet per slide (`~12–15` words/bullet, `18.5 pt` `Arial`): (1) 3-pillar tradeoff, (2) 3 system mechanisms in exact `1 → 2 → 3` order, and (3) verified headline numbers in `#1CA01C` green + italic `#0B77C5` blue paper invite (*"see our paper for details!"*).
