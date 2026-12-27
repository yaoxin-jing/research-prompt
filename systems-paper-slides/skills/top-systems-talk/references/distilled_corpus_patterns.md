# Distilled Corpus Patterns: Top Systems vs. Systems-Security Talks

Empirical synthesis across 10 reference conference and seminar slide decks from **SOSP ('23, '25), OSDI ('26), NSDI ('26 ×2), ASPLOS ('25), NDSS ('25, '26), IEEE S&P Workshop ('25), and MIT / Stanford / UC Berkeley**.

---

## 1. Quantitative Benchmarks Across Venues

| Metric | Pure Systems Talks (SOSP / OSDI / NSDI / ASPLOS) | Systems-Security Talks (NDSS / IEEE S&P / Agent Security) | Target Rule in `top-systems-talk` |
|---|---|---|---|
| **Aspect Ratio** | `16:9` (100% of decks) | `16:9` (100% of decks) | Always `LAYOUT_16x9` unless venue specifies otherwise |
| **Words per Slide (Median)** | **15 – 29 words** (*Murakkab* 17, *LithOS* 27.5, *JITServe* 28.5, *RLBoost* 29, *Cinnamon* 44, *vLLM* 7) | **34 – 64 words** (*AirGap/Conseca* 34, *IsolateGPT* 61, *ACE* 61.5, *MIT/Stanford/Berkeley* 64) | **10–20 words** median (*Murakkab* OSDI '26 airy high-level target); **≤ 45–55 words** max on Setup/Summary |
| **Logical Stages & Annotated Slides (15m)** | **16–23 stages** expanded across **60–76 progressive annotation slides** (*Murakkab* `76`, *LithOS* `30+`, *vLLM* `38`) | **14–16 base stages** (`40–65` slides with attack-trace builds) | **`60–70` progressive-annotation `.pptx` slides** (`~16–20` stages × `3–6` annotation beats each, `~11–13 s/click`), matching *Murakkab* OSDI '26 |
| **Canvas Allocation** | **70–80% visual + open white space** (4–6 clean blocks, dual plots), 20–30% short labels | **60–70% visual** (system dataflow + threat cards), 30–40% text | **`~60–70%` open `#FFFFFF` white space** + high-level visual stage; zero multi-band progress chrome |
| **Dominant Background** | **Pure White (`#FFFFFF`)** from Title to Summary (*Murakkab* OSDI '26, *LithOS* SOSP '25, *vLLM* SOSP '23, *Cinnamon* ASPLOS '25) | Crisp White (`#FFFFFF`) in 4/4 decks | **Pure White (`#FFFFFF`) on all slides** (Title, Bumpers, Content, Summary) with 2-line semantic headers (see `murakkab_osdi26_style.md`) |

---

## 2. Six Signature Visual Devices from Top Systems Winners

### Device A: The "Answer-First / Bookend System Card" (*LithOS* SOSP '25, *MIT/Stanford/Berkeley*)
- *LithOS* Slide 5 introduces the entire system on Slide 5 (left: 3 compact bold-metric groups — *Fully transparent*, *Better performance: `13×`, `3×`, `1.6×`*, *Easy resource saving: `25%`*; right: clean stack diagram placing LithOS between PyTorch/vLLM and GPU TPCs) and **re-displays that exact slide on Slide 30 during Q&A**.
- *MIT/Stanford/Berkeley* displays `Executive summary` (`01`, `02`, `03`) upfront and repeats it at each part boundary with inactive items dimmed (`#CBD5E1`).
- **How to apply:** Put an **Answer-First Executive Summary** on Slide 2 (Problem → Numbered Pillars → 4 Headline KPI badges) and echo those exact numbered pillars in the top tracker and on the final Q&A Conclusions slide.

### Device B: Concrete Bottleneck Timeline or Attack Trace (*vLLM*, *JITServe*, *RLBoost*, *ACE*, *IsolateGPT*)
- Abstract bullet claims (*"Existing systems leak state"* or *"Scheduling is hard"*) fail to convince systems reviewers.
- Show a **concrete micro-trace**:
  - *Memory/Storage:* Logical blocks vs. physical pages (*vLLM*, read-only GPU page sharing).
  - *Scheduling/Execution:* Horizontal time axis showing GPU/worker lanes and highlighting idle bubbles or deadline misses in red (*LithOS*, *JITServe*, *RLBoost*).
  - *Security/IFC:* Concrete request/message trace showing where untrusted tags or prompts cross a boundary, marked with `×` or warning callout (*IsolateGPT*, *ACE*).

### Device C: Side-by-Side "Why Prior Architectures Break" (*RLBoost*, *Cinnamon*, *LithOS*, *ACE*)
- Contrast 2–4 prior paradigms visually before detailing your mechanism:
  - *Schematic failure comparison:* Draw *Colocated* vs. *Decoupled* (*RLBoost*) or *Stage 1 / Stage 2 comms* (*Cinnamon*) with explicit red `[X]` badges on the broken step.
  - *Design-space matrix:* Map rows directly to numbered problem tensions `[1] [2] [3]` so the table reads top-down as an inevitability argument for your design column.

### Device D: Parallel Visual Skeletons Across Sibling Slides (*AirGap/Conseca*, *LithOS*, *Cinnamon*)
- When presenting 2–4 mechanisms or pillars, keep the **header grid, tracker bar, left-exhibit bounding box (`x=0.5..5.95"`), and right-proof column (`x=6.18..9.5"`) in identical coordinates** across slides.
- Eye-tracking effort drops to near zero because the audience already knows *where* the invariant strip, the diagram, and the 3 proof bullets sit.

### Device E: Transition Questions & Bottom Punchlines (*Murakkab* OSDI '26, *JITServe* NSDI '26, *LithOS* SOSP '25)
- Before evaluation (or between major design challenges), a crisp **question header** (*"How much resource-efficiency does Murakkab unlock?"*, *"RQ1: To what extent does X overhead affect TTFT?"*) resets audience attention.
- Beneath complex multi-step diagrams or multi-model chart rows, a **single bold colored sentence** (*"Thread-block-level scheduling in software!"*, *"JITServe achieves 1.4×–6.3× goodput..."*) crystallizes the takeaway.

### Device F: On-Chart Callouts & Baseline De-Emphasis (*RLBoost*, *Cinnamon*, *LithOS*)
- Never dump raw matplotlib/PDF paper figures with tiny 8pt fonts onto a slide.
- Rebuild key evaluation plots as **native PowerPoint charts** (or high-DPI presentation redraws with `≥ 12–14 pt` labels):
  - Render baselines in **muted slate gray (`94A3B8`)** and your system in **strong primary blue/navy (`2E75B6` / `1F4E79`)**.
  - Overlay a **high-contrast callout badge** (`↑ 10× density`, `+2.5% P99 overhead`, `Hot pool: ~4 s`) directly inside the chart canvas near the focal bar/point.
