# Review, Factual Audit, and Reporting

A slide build script that exits `0` says nothing about whether the slides are legible, uncluttered, or faithful to the paper. Inspect the rendered 480p contact sheets, audit every drawing against the paper, and report honestly what was checked.

## The inspection loop

1. **Check storyboard & speech budget first:**
   ```bash
   talk check-storyboard storyboard.md
   talk speech storyboard.md --target 13.5m
   ```
   Fix missing storyboard sections or spoken overruns in `storyboard.md` *before* touching slide coordinates.
2. **Fast slice loop on changed slides:**
   While iterating on a tricky diagram or progressive build sequence (e.g., Slides 7–8), run:
   ```bash
   talk inspect Deck.pptx --slides 7-8
   ```
   Read `<out>/inspect/<Deck>-slides-7-8/sheet-1.png` immediately via `read_file`.
3. **Full-deck 480p review & join check:**
   Once all slides build cleanly, run:
   ```bash
   talk inspect Deck.pptx
   talk joins Deck.pptx
   ```
   Read **every** `<out>/inspect/<Deck>/sheet-N.png` via `read_file`. On every frame ask four questions:
   - **1-second focus & 480p legibility:** Can I tell immediately what object to follow, and read every single label at `854×480` without squinting?
   - **Speech-to-visual match:** Does what is drawn on Slide `N` match the spoken beat `SN` in `storyboard.md`—with sentences in notes and only short labels (`≤ 28` words) on screen?
   - **Clean geometry:** Are titles strictly 1 line, margins respected (`≥ 50%` open white space), and all arrows, packets, and labels completely free of overlaps or overflows?
   - **Continuity across joins:** Do progressive slides (`S6 → S7 → S8`, `S4 → S11`) keep shared actors in the same coordinates without jarring jumps?
4. **Fix the most distracting failure first**, rebuild, and re-read the contact sheet until `hard_errors: 0` and every visual frame is crisp.

## Pre-delivery checklist

- [ ] **Strictly monotonic progressive sequences ("only show more, never less"):** Within every multi-slide progressive sequence, verify no earlier block, arrow, or annotation callout disappears on subsequent beats (`step >= k`, never `step === k`), and all cumulative annotations sit in pre-planned non-overlapping positions.
- [ ] **No unexplained abbreviations or clipped shorthand:** Audit all on-screen slide text and replace jargon acronyms (`RCE`, `TCB`, `RO`, `VRAM`, `TTFT`, `DIFC`, `IPC`, `kLoC`, `MPS`, `Fig.`) and clipped words (`sys`, `net`, `conns`, `init`) with crisp plain-English phrases (`engine exploits`, `trusted core`, `read-only`, `GPU memory`, `time-to-first-token`, `information-flow monitor`, `system prompt`, `startup`).
- [ ] **Strict terminology consistency, define-before-use & `1 → 2 → 3` pillar mirroring:** Audit all actor names, asset names, and challenge/pillar terms (`Enforcement`, `Efficiency`, `Elasticity`) across every slide to verify zero synonym drift (`users` vs. `tenants`/`clients`, `User` vs. `User Proxy`, `Model Provider` vs. `we`), confirm every pillar is defined in Entity Requirements / Challenges *before* scoring Today's Deployment Tradeoff, and confirm Overview → Deep Dives → Synthesis → Summary unfold in the **exact same `1 → 2 → 3` order** (with any multi-challenge pillar unfolding `(1/2) → (2/2)` and closing with an explicit green payoff).
- [ ] **Enclosing enforcement boundaries & accurate directional threats:** Verify NO blocked red `×` arrow points *into* the Trusted Monitor / Enforcer (draw the Monitor as an enclosing green perimeter and route blocked arrows *outside* toward explicit external pills like `Provider / Outside` or `User / Outside`, intercepted dead on the border by red `×` badges). Verify every entity threat arrow points strictly between the true attacker and victim.
- [ ] **Concise & precise text — zero visually busy slides:** Audit every rendered frame for visual density (`≥ 60%` open `#FFFFFF` whitespace, `3–8` words per callout/card, `10–20` words/slide median). Cut wordy callouts, redundant small sub-text inside boxes, and unnecessary outer frames, or split crowded diagrams across extra progressive slides until every frame reads effortlessly in 1–2 seconds.
- [ ] **Plain-English numbered mechanism steps (`1. → 2. → 3.`) & zero redundant sub-text:** Replace cryptic YAML/code syntax (`guard: []`, `donation: []`, `seal(cap, k)`) with plain-English slots/steps; remove duplicate small paragraph explanations inside paired blocks; align paired slot-to-step rows straight horizontally 1-to-1; keep Challenge → Solution actor cards at identical coordinates.
- [ ] **Reviewer-proof scientific claims & non-conflated evaluation headlines:** Verify every baseline tradeoff score matches Paper Table 1 verbatim; confirm no evaluation headline conflates orthogonal axes (e.g., separating memory density `N×` from throughput parity up to `K` workers); preserve exact qualifiers (`up to M×`) and dynamically rescale Y-axes if any hardware tier is subsetted (with `grep` confirming zero stale metrics across all slides and notes).
- [ ] **100% natively editable PowerPoint slides & synced live SVG preview:** Verify `ppt/media/` contains **no** rasterized diagram, annotation, or chart PNGs—every box, label, arrow, dashed highlight border, dotted leader line, faded background layer, tag badge (`●`, `○`, `■`, `□`), checkmark, icon, and plot element is a native editable PowerPoint shape/text/chart. Run `pptx_to_svg.py -o <out_dir>` (never `-o <out_dir>/svg`), inspect edited slides as `180 DPI` PNGs via PyMuPDF for 1-word wraps/overlaps, and verify every slide in the interactive HTML preview carries non-empty speaker notes (`notes_data[str(idx)]["text"]`).
- [ ] `talk check-storyboard storyboard.md` passes (4 decisions, budgeted headings, `[visual beat]` annotations, and `## Simplifications` present).
- [ ] `talk speech storyboard.md` passes within `±10%` of the agreed speaking target, and every live slide has embedded speaker notes from `storyboard_notes.json`.
- [ ] `talk inspect Deck.pptx` reports `ooxml_valid: true` and `hard_errors: 0` (zero text overflows, zero sibling overlaps, zero out-of-bounds shapes).
- [ ] Every claim, symbol, component name, and benchmark number was checked against `[project] sources`; no draft `todo:` notes appear anywhere.
- [ ] Colours come exclusively from `palette.json` (`colour()` / `R.*`), with one locked meaning per colour and greyscale-safe text/symbol labels.
- [ ] No text below `MIN_SIZE` (`12 pt`); live slides average `~18–28` words on screen (labels + 1-line claim title only; zero prose paragraphs).
- [ ] Every content slide has a 1-line top-left claim title in the fixed header band, and progressive builds carry spatial anchors across joins (`talk joins`).
- [ ] **No slide is "grey boxes and a red mark":** each draws the actual physical/logical thing behaving (VRAM bars, chassis, tagged packets on pipes, socket locks, sealed envelopes, timelines).
- [ ] **No picture claims anything false:** every arrow, boundary, and state shown on screen exists in the real system (no forbidden shortcuts drawn between isolated components; no intermediate state the design avoids).
- [ ] Every mechanism is motivated by a concrete failure on the running example first, and contrasted with the naive approach on screen.
- [ ] Live deck closes on a bookend System Map + Takeaways Q&A summary slide (no bare *"Thank You!"* slide), followed by References and labeled Q&A Appendix slides.

## What to report

Keep the final report concise and result-first:
1. **Paths & commands:** Clickable `file://` links to `<Deck>.pptx`, `storyboard.md`, `talk-project.toml`, builder script, and the `sheet-N.png` contact sheets (plus `<out>/versions/v<N>` if a prior draft was archived).
2. **Metrics:** Total slide count (live + appendix), spoken duration vs. slot target (`talk speech`), and average/median on-screen words per live slide (`talk inspect`).
3. **What was verified vs. not verified:** State clearly which 480p contact sheets, OOXML checks, geometry checks, and join checks were verified, and note honestly that native PowerPoint/Keynote chart styling and live spoken delivery feel should be spot-checked by opening `<Deck>.pptx` in PowerPoint or Keynote.
4. **Simplifications relative to sources:** List every deliberate visual simplification recorded in `storyboard.md` (merged helper actors, rounded bar numbers, formal terms deferred to Appendix/notes), plus any open content question for the author.
5. **On feedback rounds:** Answer the user's items one by one (`done`, `done differently + why`, `decision needed`).
