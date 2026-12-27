# Visual Language for Systems & Security Slides

Slides should match the paper's figures: same palette meanings, same vocabulary, same clean white page background. A reader who has seen Figure 1 of your paper should immediately recognize every object on your slides.

## Build 100% natively editable PowerPoint diagrams & charts (NEVER paste flat diagram PNGs!)

- **First, inspect every figure, listing, and table in the paper PDF** (`talk pdf-crop paper.pdf --list-captions` + PyMuPDF page reads) so you get **100% of the topology, arrow directions, field names, and numbers right**.
- **Do NOT paste raw paper figures OR pre-rendered PNG diagrams onto live slides.** When a diagram is baked into a PNG picture, the presenter cannot edit text, tweak colors, move a callout box, or update a number in PowerPoint or Keynote.
- **Construct every slide directly from native editable PowerPoint primitives (`pptxgenjs` `addShape`, `addText`, `addChart`, post-processed with `scripts/apply_theme.js`):**
  - **Boxes & callouts:** Native `rect` / `roundRect` shapes with `1.5–2.0 pt` borders and embedded editable `Arial` / `Courier New` text (`margin: 0` or `0.04"`).
  - **Arrows & dotted leader lines:** Native `line` connectors with `endArrowType: "triangle"` (solid flow), `dashType: "dash"` (RO mapping / highlight box), and `dashType: "sysDot"` + `endArrowType: "oval"` or `"triangle"` (Murakkab leader lines & curved/segmented red conflict indicators). Always pass `flipH: x2 < x1` and `flipV: y2 < y1` for diagonal/reverse `pptxgenjs` lines!
  - **Faded-canvas overlays:** Draw the exact same native shapes in muted pastel tints (`#FDF2EA`, `#F7F1FA`, `#EBF7FC`, `#D4D4D4` stroke, `#B0B0B0` text) behind crisp native `#EAEAEA` question boxes so even faded slides remain 100% editable in PowerPoint.
  - **Native editable charts & plots:** Use native PowerPoint shapes (axis box, gridlines, proportional bar rects, line segments, marker ellipses, editable value labels, focal dots & callout boxes) or native `addChart` objects so every label, bar, and annotation is editable directly inside PowerPoint.
  - **Icons & badges:** Compose clean geometric vector icons (`User`, `Provider`, `Cloud`, `GPU`, `Lock`, `Key`, `Shield !`, `●`, `■`) directly from native PowerPoint shapes (`ellipse`, `rect`, `roundRect`, `line`, `homePlate`/`pentagon`), keeping **zero embedded raster PNGs** across the deck.
- **Arial-safe Unicode rule:** macOS/Windows `Arial` lacks `✓` (`\u2713`), `□` (`\u25a1`), `①..⑤`, `∅`, `❏`. Draw checkmarks as two native green `line` strokes or use clean ASCII/Arial-safe `×`, `→`, `•` symbols rather than tofu-prone Unicode characters.

## Colour by meaning (`talk palette`)

- Load every colour from `<out>/palette.json` (`talk palette`) by semantic name (`colour("Provider")`, `colour("User")`, `colour("Monitor")`) and neutral role (`R.ink`, `R.grey`, `R.pale`, `R.failure`, `R.highlight`)—**never scatter raw hex literals across slide code**. When `[palette] preamble` is configured in `talk-project.toml`, LuaLaTeX resolves the paper's exact `xcolor` definitions automatically.
- **Lock one meaning per colour for the entire talk:**
  - If the Provider's weights/tags (`■□`) are blue, the User's prompts/KV (`●○`) are orange/amber, the Trusted Monitor TCB is teal/green, and blocked attacks / zero-authority untrusted components (`Owns: NONE`) are red, keep those exact assignments from Slide 2 to Slide 21.
- **Neutral roles:**
  - `INK` (`#1E293B`): primary text and active strokes/arrows
  - `GREY` (`#64748B` / `#94A3B8`): inactive context, chassis outlines, and **all baseline chart series**
  - `PALE` (`#F1F5F9`): dimmed background context and neutral containers
  - `FAILURE` (`#DC2626`): blocked pipes (`×`), leaks, OOM overflows, and untrusted zero-authority traps
  - `HIGHLIGHT` (`#D97706`): the single callout badge the speaker is pointing at right now
- **Labels carry every role (greyscale-safe):** Colour reinforces a symbol or label (`●`, `■`, `RO`, `×`, `Owns: NONE`), never replaces one.
- **Clean white background (`#FFFFFF`):** Matches printed paper figures, maximizes projector contrast in bright conference rooms, and integrates paper TikZ/chart visuals seamlessly.

## Typography & the short-text rule

- **Font:** `Arial` (universal across macOS, Windows, PowerPoint, Keynote, and LibreOffice) with Arial-safe symbols (`● ○ ■ □ × → [1] [2] [3]`; never `①..⑤`, `∅`, `❏`, `✕` which render as missing-glyph tofu boxes in Arial).
- **Sizes (`16:9` `10" × 5.625"` canvas):**
  - Top-left claim title: `22 pt` bold (`1` line)
  - Primary diagram actors / KPI headlines: `16–32 pt` bold
  - Secondary object labels / chart axes: `12–15 pt` (`MIN_SIZE = 12 pt` so every word is legible on 480p contact sheets)
- **Concise & precise text — never make a slide look busy (`10–20` words median, `≥ 60%` open white space):**
  - Keep every card, callout, and bullet **concise and precise** (`3–8` words per label/callout, 1 top-left claim title).
  - **Never stuff multi-line prose or redundant small sub-text inside boxes.** If a diagram looks visually busy (too many borders, competing callouts, or cramped lines), cut text first, remove unnecessary outer frames, and split dense beats across progressive slides. Spoken sentences belong in `storyboard.md` → PowerPoint speaker notes!

## Draw the thing, not a box for it

The weakest systems slides are three grey rectangles with a red `[X]` and 25 words of explanation stuffed inside each rectangle.

Before coding any slide, ask: *"What physical or logical object is my narration talking about, and how does it behave?"* If your answer is *"boxes and bullet text"*, redesign the visual:

- **Servers & accelerators:** Draw a server chassis showing its physical `GPU` dies inside, not just a word `"Cloud"`.
- **Memory & capacity (`GiB`, cache blocks):** Draw a **proportional capacity bar** (`64 GiB` wide) that physically fills up and overflows past the boundary in the baseline—then bring back that *exact* bar packed with `1` shared read-only block plus isolated per-user slices in your design!
- **Time & latency (e.g., `60 s` cold vs. `4 s` hot):** Show time lost or saved as **proportional horizontal lengths** (`7.4"` bar vs. `0.5"` bar), so a `15×` gap is felt visually before the number is even read.
- **Information flow & security enforcement:** Draw **packets carrying tag badges (`●`, `■`) moving along pipes**, a **Policy Gate checkpoint** where `■` physically drops off so only `●` exits, **two-socket policy cards** where an empty dashed socket snaps shut with a lock, and **sealed handles** sitting in an untrusted scheduler's pool.
- **Code / trusted-core footprint (lines of code):** Draw **proportional horizontal bars** next to a bold `0 core engine edits` callout rather than dense prose paragraphs.
- **Equations & formal rules:** If a formula appears on screen, tie each symbol by colour or a leader line directly to the part of the diagram it governs.

## Overlaps & factual drawing accuracy

- **Nothing overlaps anything**—including arrows crossing dashed container labels, data badges colliding with chart bars, or 2-line titles spilling into diagram tops. Compute endpoints on box boundaries (`gap ≥ 0.10"`).
- **No picture claims anything false:** Audit drawings as strictly as prose! Never draw an arrow between two components that never communicate directly in the real architecture (e.g., if `Worker` maps weights via a per-node `Page Manager` and receives requests only via `Policy Gate`, never draw `Provider → Worker` bypassing them).

## Attention, dim-don't-delete, and layout grid

- **One focal change per slide (`≤ 6` active elements).** A conference audience tracks one visual mutation per beat.
- **Dim, don't delete, surrounding context:** When zooming from the full System Map (Slide 6) into Pillar 1's serving pipe (Slides 7–8), keep `[2] Sealed Pool` and `[3] RO GPU` visible in `R.pale` / `R.grey` at the bottom edge so the audience never loses where the pipe sits in the system.
- **Named layout grid:** Define explicit coordinate constants (`const BAR_X = 0.85, BAR_W = 6.75;`) inside `x ∈ [0.50", 9.50"]`, `y ∈ [0.34", 5.05"]` (leaving `y ∈ [5.12", 5.50"]` clear for the bottom-right slide number). Reserve space upfront for objects added in subsequent progressive build slides so anchored boxes never shift sideways between slides.
