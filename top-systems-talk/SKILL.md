---
name: top-systems-talk
description: >-
  Self-contained top-tier computer systems and security conference slide workflow
  (SOSP, OSDI, NSDI, ASPLOS, EuroSys, SIGCOMM, FAST, ATC, NDSS, USENIX Security, IEEE S&P).
  Covers end-to-end editable PowerPoint (.pptx) generation: project setup, get-content-right-first
  source verification, storyboard-and-speech-budget before code, Murakkab (OSDI '26) high-level
  progressive-annotation visual language, native pptxgenjs + OOXML validation + pure-Python
  pptx-to-SVG preview, 480p contact-sheet QA, and versioned feedback rounds. Use this skill
  whenever creating, refining, or reviewing conference talk slides for a systems or security paper.
---

# Top Systems & Security Conference Slides

A slide deck here has one job: **highlight the paper's core idea at a high level so it feels immediately clear—and motivates a conference attendee who has not read the paper to go read it.** It is *not* a dense paper dump read aloud from crowded boxes on a screen.

By default, follow the **[Murakkab (OSDI '26) High-Level Conference Style](references/murakkab_osdi26_style.md)**: pure `#FFFFFF` zero-chrome slides, `10–20` words/slide median, `~60–70%` open white space, **progressive step-by-step visual annotations across `60–70` slides** (`~16–20` core stages expanded across `3–6` annotation/build beats each, just like *Murakkab*'s 76-slide OSDI '26 deck), centered application & core-tension bumpers, a clean conceptual running example with **zero premature evaluation numbers**, faded-diagram leader-line question callouts, color-coded mechanism annotations, and progressively revealed white-canvas dual evaluation plots.

The pipeline:
**`0. project setup → 1. get the content right first → 2. storyboard before code → 3. build the slides → 4. draft, inspect, fix → 5. final check & packaging → 6. feedback rounds.`**

Read the worked example [examples/checkpoint_tradeoff_deck.js](examples/checkpoint_tradeoff_deck.js) before writing a slide builder; it shows every convention below in use. All required `.pptx` theming (`scripts/apply_theme.js`), OOXML schema validation (`scripts/office/validate.py`), and pure-Python `.pptx` → SVG conversion (`scripts/pptx_to_svg.py`) are bundled directly inside this skill. Use the companion `research-video` skill when a narrated Manim research video is requested.

## Tools

All checks and utilities run through one entry point from anywhere inside a talk folder:

```bash
T=~/.gemini/config/skills/top-systems-talk/scripts/talk
$T palette                                    # resolve talk-project.toml / LaTeX palette -> <out>/palette.json
$T check-storyboard storyboard.md             # verify 4 decisions, beats/joins, simplifications & speech budget
$T speech storyboard.md --target 13.5m        # speech time per part BEFORE building + <out>/storyboard_notes.json
$T figure paper/figures/arch.tex --png        # compile a paper TikZ figure -> SVG, PDF, 300-DPI PNG + node JSON
$T svg Deck.pptx -o qa/inspect/Deck_native    # convert native .pptx -> vector SVGs (pure Python, no LibreOffice)
$T inspect Deck.pptx --slides 7-8             # fast 480p preview & geometry check on slides 7..8 only (<0.5 s)
$T inspect Deck.pptx                          # full OOXML validate + 480p 3x3 contact sheets + layout/word gates
$T joins Deck.pptx                            # check spatial anchor continuity across consecutive slides
$T archive --label "round-1"                  # snapshot Deck.pptx, storyboard.md & scripts -> <out>/versions/v<N>/
$T out | root                                 # print <out> or project root
$T video ...                                  # delegate to sibling research-video CLI for narrated Manim videos
```

## Working fast

Most of slide authoring is the loop *"change, build, look"*. Keep that loop tight and run independent work in parallel:

- **Inspect only the slides you are working on.** `$T inspect Deck.pptx --slides 7-8` checks and renders only slides 7 to 8 (`7`, `7-`, `-4` also work) into `<out>/inspect/<Deck>-slides-7-8/` in under half a second. Reserve full-deck inspection for the end of a round.
- **Never guess coordinates blindly.** Plan every diagram on a named grid (`X0`, `X1`, `Y`, `UNIT`) inside the safe `10.0" × 5.625"` layout budget (`x ∈ [0.50, 9.50]`, `y ∈ [0.30, 5.10]`).
- **Share layout builders across progressive slides.** When Slides 6, 7, and 8 walk one serving pipe—or Slide 4 and Slide 11 contrast the same `64 GiB` GPU memory bar—draw both from one shared helper function so anchored objects stay at identical pixel coordinates across the slide transition.
- **Keep each slide's stage light.** Show at most `≤ 6` active focal objects; dim surrounding context to `PALE` / `GREY` rather than crowding 15 boxes onto one frame.

## Contract

- Deliver the editable presentation `<deck>.pptx` (with budgeted speaker notes embedded on every live slide), `talk-project.toml`, `storyboard.md`, and the reproducible builder script in `scripts/`. Keep iterating until all schema, word-budget, overlap, overflow, and 480p visual checks pass—or report the exact blocker.
- Keep `<out>` (default `qa/`) out of git (check and add to `.git/info/exclude` if inside a git repository). Storyboards, configs, and builder scripts are committable; commit only when asked.
- **Confidentiality:** Research papers are often under double-blind review. Never send unpublished text, figures, or speaker scripts to external cloud services (`confidential = true`).
- **Honest report:** Report the `.pptx`, `storyboard.md`, and contact-sheet paths, the commands run, spoken length vs. target, on-screen word counts, what was verified (480p contact sheets, OOXML schema, font-metric overflows, sibling overlaps, join continuity) and what was *not* (native PowerPoint/Keynote chart engine rendering and live spoken pacing, which the user checks in PowerPoint/Keynote), plus **every simplification** the slides make relative to the paper sources.

---

## 0. Project setup (once per project)

Look for `talk-project.toml` (or `explainer-video.toml`) at the project root. If none exists, create `talk-project.toml` from [talk-project.example.toml](talk-project.example.toml), filling what the paper or repository settles:

- **`[project]`**: `spelling` (`American` or `British`), `vocabulary` (a `.tex` macro file or term list), `sources` (code, `.tex` result macros/tables, paper PDF—**newest first**), `running_example`, and `confidential`. Inspect project files first; ask the user only for what the sources do not settle.
- **`[palette]` / `[colours]` / `[roles]`**: If the paper has a LaTeX/TikZ figure colour preamble, set `[palette] preamble` and `texinputs`: LuaLaTeX resolves every defined colour and `\colorlet` mix to hex in `<out>/palette.json` so `colour("Name")` matches the paper's figures identically. Otherwise define semantic domain names (`Provider`, `User`, `Monitor`) in `[colours]` and neutral roles (`ink`, `text`, `grey`, `pale`, `failure`, `highlight`) in `[roles]`.
- **`[target]`**: `slot_minutes` (e.g., `15.0`), `speaking_minutes` (`~85–90%` of slot, e.g., `13.5`), `words_per_second` (`2.4`), `max_slide_words` (`28`), and `main_slides`.

Verify setup with `$T palette` before writing the storyboard.

## 1. Get the content right first

Before designing layouts, ground every technical fact line-by-line in `[project] sources`:

- **Verify every claim, arrow, field name, and number against the paper's exact text, listings, and tables.** Abstracts and rough memories can drift from listings and evaluation figures; draft manuscripts may also contain internal `todo:` notes or unrun placeholders that must never leak onto slides. Score baseline tradeoffs strictly against the paper's exact comparison table, and **never conflate orthogonal evaluation metrics in a punchline headline** (e.g., separate *memory density* `N×` from *throughput parity* up to `K` workers, and keep exact qualifiers like `up to M×`).
- **Keep Motivation conceptual and consistent—never leak premature benchmark numbers.** Opening examples and baseline tradeoff slides (`Slides 4–7`) must explain *who* holds *what* state and *why* naive sharing or replication fails using persistent visual tags (`●`, `■`), **without** dropping testbed-specific benchmark numbers (such as exact per-user GiB or cold-start seconds) before `Experiment Setup`. Every challenge question raised on the running example must carry consistently through the tradeoff, `"We need:"` transition, and design slides.
- **Lock the project's exact vocabulary and symbols.** Extract the paper's exact component names (`Policy Gate`, `Page Manager`), capability grants (`1-use unseal + slot-binding`), formal symbols (`● ■`), and honest apples-to-apples chart baselines. Translate cryptic listing/YAML syntax (`guard: []`, `donation: []`) into crisp plain-English conceptual labels on live slides while staying 100% faithful to the paper's semantics. Keep actor names minimal and exact (`User`, `Model Provider`—never `"we"` when a specific party acts).
- **Reuse the paper's true dataflow topology & enclosing security boundaries.** Make sure every arrow points between the exact actors that communicate in the real architecture. **Never draw a blocked red `×` arrow pointing *into* the Trusted Monitor / Enforcer** (which reads backwards as *"cannot talk to Monitor"*): instead draw the Monitor as a **soft green enclosing boundary** around confined processes and draw blocked red arrows trying to **escape outside** to explicit external targets (`User / Outside`, `Provider / Outside`), stopped dead on the green border by white-haloed red `×` badges. **Never draw an arrow, state, or shortcut that the system forbids** (*"No picture claims anything false"*).
- **Record simplifications as you make them.** Whenever you distil a multi-process subsystem into one high-level conceptual frame or round a headline latency number, log it immediately under `## Simplifications` in `storyboard.md` so it appears in your final report.

## 2. Storyboard before code

Read [storyboard](references/storyboard.md). Plan the entire explanation in `storyboard.md` before writing a single line of `pptxgenjs` or Python slide code:

1. **Visual thesis:** One sentence the attendee should walk out of the room remembering. Every slide must serve it.
2. **Audience, misconception, and "the aha":** Default audience is a reader of the target venue (SOSP/OSDI/NSDI/NDSS) who has *not* read the paper. Name the naive belief or question they hold beforehand (*"Why not share one vLLM, or run one container per user?"*), and identify the single **"aha" visual beat**—giving it its own unhurried slide.
3. **Arc:** `Problem (on concrete running example) → Naive approaches failing on screen → Core Idea & Numbered System Map → Mechanism in progressive beats → Measured Payoff → Generalisation & Bookend Summary`. **Each slide proves ONE thing** (*"A slide that needs two ideas is two slides"*). State the idea *before* system jargon, and show the complete **system map** *before* zooming into individual mechanisms.
4. **Narration with visual beats first:** Write every spoken slide script (`- S4 "Spoken sentences..." [visible objects & action on screen]`) before code. If you cannot narrate a slide cleanly in 25–55 seconds, the visual design is not ready. **Walk one concrete instance element-by-element before stating the general rule.**
5. **Joins (spatial hand-offs) and claim titles:** For every slide, specify what visual object it **inherits** from the slide before and **hands** to the slide after (`[join: dims [2],[3] from S6; zooms into top Gate pipe]`). Transform an established diagram across progressive build slides rather than wiping and inventing an unrelated layout. Every slide carries a single-line top-left **claim title** in a fixed reserved band (`"A shared engine mixes every secret together"`, never `"Background"`).
6. **Beat plan (shot list) for the hardest mechanism first:** Write `Audience question → Visible object/action → Insight → Duration`. If a mechanism needs a paragraph of on-screen text to be understood, redesign the visual action. Show **cause and consequence on separate progressive slides**, and contrast the **naive approach failing** directly against your mechanism on the **exact same visual object** (e.g., `64 GiB GPU bar OOM` on S4 → `64 GiB GPU bar packing shared read-only weights + isolated user slices` on S11).
7. **Time budget (`$T speech storyboard.md --target 13.5m`):** Spoken narration sets talk length (`~2.4 words/s` + `1.0 s` slide turn). Run `$T check-storyboard storyboard.md` and `$T speech` after every narration edit; cut overruns in `storyboard.md` *before* building slides.
8. **Verify every beat against the paper's example:** Every visual beat must be something the paper's architecture and example actually support. When starting a new talk (unless the user asked to generate the `.pptx` immediately in one shot), show the storyboard, beat list, and speech budget against the slot target before building.

## 3. Build the slides

Read [Murakkab OSDI '26 style](references/murakkab_osdi26_style.md) and [visual language](references/visual-language.md) before drawing, and [PowerPoint pitfalls](references/pptx-pitfalls.md) before debugging.

```javascript
const PAL = JSON.parse(fs.readFileSync("qa/palette.json", "utf8"));
const NOTES = JSON.parse(fs.readFileSync("qa/storyboard_notes.json", "utf8"));
const P = PAL.pptx.colours, R = PAL.pptx.roles;
const colour = (name) => P[name] || R[name]; // semantic names, never raw hex literals!
```

- **100% natively editable PowerPoint shapes (NO flattened diagram PNGs!).** Never render an entire slide diagram, annotation overlay, or chart into a flat PNG image and paste it onto a slide. Build every box, text label, callout annotation, dashed highlight border (`dashType: "dash"`), dotted leader line (`dashType: "sysDot"`), arrow (`endArrowType: "triangle"`), tag badge (`●`/`■`), icon, and chart using **native editable PowerPoint shapes, text boxes, and charts** (`pptxgenjs` `addShape`/`addText`/`addChart`, post-processed with `scripts/apply_theme.js`) so the user can click, move, recolor, and edit every word and shape directly inside PowerPoint or Keynote. Even faded-background slides (`~20%` opacity diagram behind 3 question boxes) must draw the faded diagram as native PowerPoint shapes in muted pastel tints rather than a flat PNG.
- **Strictly monotonic progressive builds ("only show more, never less").** Within any progressive annotation sequence on the same stage, once a block, arrow, or callout annotation appears, **keep it visible at the exact same coordinates on all subsequent slides of that stage** (`step >= k`, never `step === k`!). Never let an earlier annotation vanish when revealing the next one—disappearing elements hide what is new. Plan non-overlapping positions for all beats upfront so the final beat cleanly displays the full cumulative story.
- **Avoid abbreviations and jargon acronyms on slides.** Never drop unexplained acronyms or truncated shorthand (`RCE`, `TCB`, `RO`, `VRAM`, `TTFT`, `DIFC`, `IPC`, `kLoC`, `sys`, `conns`, `init`) onto slides. Write crisp plain words (`engine exploits`, `trusted core`, `read-only`, `GPU memory`, `time-to-first-token`, `information-flow monitor`, `system prompt`, `startup`) so attendees outside your narrow sub-area understand every label in one glance. Restrict abbreviations strictly to universally understood domain nouns/proper names (`LLM`, `GPU`, `KV`, `CUDA`).
- **Strict terminology consistency & `1 → 2 → 3` pillar mirroring across the entire deck.** Define one canonical vocabulary for all entities, assets, and core problem pillars (`Enforcement`, `Efficiency`, `Elasticity`) up front in `storyboard.md` and use those **exact same words** consistently on every slide—from running example → 2-over-1 entity/threat triangle → challenges → deployment tradeoff → 3-pillar Overview → Deep Dives → Synthesis → Summary. **Unfold Design Deep-Dives, Synthesis, and Summary in the EXACT same `1 → 2 → 3` order introduced on the System Overview** (and unfold any 2-part sub-challenges cleanly `(1/2) → (2/2)` with a green payoff banner tying back to each sub-problem).
- **Concise & precise text on every slide — never make a slide look busy.** Every on-screen label, callout, and bullet must be short, exact, and immediately scannable (`3–8` words per callout/card, `10–20` words/slide median, `≥ 60%` open `#FFFFFF` whitespace). Cut filler words, eliminate redundant small sub-explanations inside paired boxes, remove heavy unnecessary outer frames, and split dense visuals across progressive beats rather than crowding one frame. All full-sentence explanations belong in speaker notes.
- **Plain-English numbered mechanism steps (`1. → 2. → 3.`) & zero redundant sub-text.** Label every multi-beat mechanism with crisp numbered steps (`1. → 2. → 3.`) using plain-English conceptual terms—no raw YAML/code dumps and no duplicate 2-line explanation paragraphs stuffed inside paired blocks. Align paired slot-to-step cards straight horizontally 1-to-1, match actor coordinates pixel-for-pixel across Challenge → Solution joins, and omit heavy outer frame boxes when pure white space frames the actors cleanly.
- **Pure-white zero-chrome slides with rich progressive annotations (`60–70` slides across `~16–20` visual stages for a 15-min talk, `10–20` words/slide median).** Narration lives in speaker notes; every individual slide stays airy (`~60–70%` open `#FFFFFF` space), while **3–6 progressive slides per stage** add native editable annotations one beat at a time—dotted leader lines, color-coded highlight frames, icon callout boxes, red blocked-attack `×` callouts, challenge `?` → solution reveals, and progressive chart series with black focal dots + boxed callouts (just like *Murakkab* OSDI '26's 76 slides). Never add top-right stage progress bars, section kickers, KPI tracker sub-strips, or dark-navy title/conclusion wrappers.
- **Two-line semantic headers (often revealed AFTER visual annotations land) & clean statement bumpers.** Pair a `26–28 pt` bold `#000000` heading with a `17–18.5 pt` bold semantic subtitle (`#000000` setup, `#E52521` red problem/silos, `#0B77C5` blue italic design maxim, `#1CA01C` green synthesis/win). On problem tradeoffs, mechanism payoffs, and evaluation plots, keep the title neutral while revealing annotations/curves, then flip the header to the bold Red/Green/Blue punchline on the final beat (`Murakkab P21, P34, P73`). Use centered full-bleed bumpers for Slide 2 (`"<Domain> is everywhere..."` + 4 well-known app icons, never engine logos), Slide 3 (2-line core tension, never repeating Slide 1's title), `"We need:"` before Design, and the Evaluation question (`"How much ... does <System> unlock?"`).
- **Step-by-step annotated diagrams, live SVG HTML preview & white-canvas dual plots.** Build the running-example workflow across `4–5` slides; lay out entities & directional red threat pills in a clean 2-over-1 triangle; fade the running example (`~20%` opacity) and pop 3 grey icon question callouts one-by-one while bolding the matching word in the subtitle; reveal evaluation curves/bars one series per slide with focal-dot callout annotations (rescaling axes cleanly if hardware tiers change); close on a crisp 3-slide bullet-by-bullet `Summary` (`~12–15` words/bullet). Pair every build with a self-contained interactive SVG HTML preview (`pptx_to_svg.py` + `storyboard_notes.json`) embedded via `<agent-embed>`.

## 4. Draft, inspect, fix

```bash
NODE_PATH=./node_modules node scripts/build_deck.js
$T inspect Deck.pptx --slides 7-8    # fast loop while refining one progressive beat
$T inspect Deck.pptx                 # full OOXML + 480p 3x3 contact sheets + geometry gates
$T joins Deck.pptx                   # verify anchor continuity across slide transitions
```

Read every `<out>/inspect/<Deck>/sheet-N.png` via `read_file`. Follow [review](references/review.md): check settled layouts at 480p, word counts, overlaps, overflows, and factual accuracy of every arrow/state (*"No picture claims anything false"*). Fix the most distracting issue first, rebuild, and inspect again. **A build script exiting `0` is never a visual check.**

## 5. Final check and packaging

Before reporting completion:
1. `$T check-storyboard storyboard.md` and `$T speech storyboard.md --target <speaking_minutes>m` pass with zero overruns.
2. `$T inspect Deck.pptx` reports `ooxml_valid: true` and `hard_errors: 0`.
3. `$T joins Deck.pptx` confirms smooth continuity across progressive mechanism beats.
4. Spot-check the title slide, the densest architecture/mechanism slides, and the closing bookend slide on the rendered PNG sheets.

## 6. Feedback rounds

User feedback on a slide deck often arrives as a bundle of visual critiques, story reorderings, and exact phrasings. Treat it as a specification:

1. **Keep the previous version.** Run `$T archive --label "before-feedback"` *before* editing anything so `<out>/versions/v<N>/` preserves the previous `.pptx`, `storyboard.md`, and scripts.
2. **Turn feedback into numbered items** mapped to sections of `storyboard.md`. Preserve the user's exact words, terms, or capitalized phrases verbatim where given.
3. **Inspect the target slides first** (`$T inspect Deck.pptx --slides N` + `read_file`) before changing layout code.
4. **General complaints become deck-wide rules.** *"Too much text on each slide"*, *"use an example first"*, *"boxes overlap"*: apply them across **every** slide in the deck, not just one frame, and record new rules in `references/`.
5. **Re-run `$T speech`** after any speaker-note change so total talk time stays within the slot budget.
6. **Report item by item:** `done`, `done differently (and why)`, or `not done (and what decision unblocks it)`—putting open user decisions first.

## References

| File | Read when |
|---|---|
| [Murakkab OSDI '26 style](references/murakkab_osdi26_style.md) | **Default conference talk blueprint:** high-level airy layout, 60–70 progressive-annotation 15-min arc, 2-line semantic headers, zero-chrome rules, native vector guardrails |
| [production patterns](references/production_patterns.md) | **Distilled production lessons (39 iterations, 66 native slides):** concise zero-clutter text, 2-over-1 entity/threat triangle, `1→2→3` pillar mirroring, enclosing Monitor boundary, plain-English 1→2→3 steps, reviewer-proof eval claims, live SVG HTML preview |
| [storyboard](references/storyboard.md) | Planning a talk: static vs. progressive builds, 4 decisions, arc, narration, beats, joins, explaining a contribution |
| [visual language](references/visual-language.md) | Drawing slides: palette by meaning, typography, high-level vector diagrams, overlaps, attention, layout grid budget |
| [PowerPoint pitfalls](references/pptx-pitfalls.md) | Debugging `.pptx` generation: z-order, text wrapping, Arial glyphs, bullet runs, arrows, charts, theme XML |
| [review](references/review.md) | Inspecting 480p contact sheets, pre-delivery checklist, factual drawing audit, honest reporting |
| [distilled corpus patterns](references/distilled_corpus_patterns.md) | Empirical metrics & visual devices across 10 real SOSP, OSDI, NSDI, ASPLOS, and NDSS decks |
| [slide archetypes](references/slide_archetypes.md) | `16:9` coordinate blueprints for all 12 Murakkab high-level slide archetypes |
| `examples/checkpoint_tradeoff_deck.js` | Before writing a builder: a minimal 4-slide progressive deck demonstrating every convention |
