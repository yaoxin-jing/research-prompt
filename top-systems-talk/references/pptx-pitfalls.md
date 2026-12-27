# PowerPoint & `pptxgenjs` Pitfalls

Real failures encountered when generating conference `.pptx` decks programmatically with `pptxgenjs` v4, `apply_theme.js`, and `python-pptx`, paired with their exact fixes.

## Layering & Z-Order

- **PowerPoint draws shapes strictly in insertion order.** A background container (`box(...)`) added *after* its label or inner arrow covers the label completely. Always draw outer chassis/containers first, inner boxes second, connectors/arrows third, and foreground packet badges/labels last.
- **Arrows crossing dashed container borders look like visual collisions** (and trigger `talk inspect` overlap errors). Either place actor boxes and arrows cleanly *outside* the chassis boundary with a `0.10–0.14"` gap, or enclose the entire sub-flow *inside* the container so `box_contains` holds strictly.
- **Sub-shapes inside composite icons (e.g., an envelope's flap and wax seal):** Keep sibling sub-shapes disjoint (`sealY > flapTop + flapH + 0.04"`), both strictly inside the outer rectangle.

## Text Wrapping, Alignment & Glyphs

- **2-line title wrap overflow:** On a `10.0"` `16:9` slide (`w = 8.95"`), a `22 pt` bold Arial title holds **at most ~52–56 characters** on one line. A 60-character title silently wraps onto a second line (`~0.76"` tall), colliding with diagrams starting at `y = 1.15"`. Keep claim titles `≤ 50` characters (`5–8` words) so every header stays 1 crisp line inside `h = 0.52"`.
- **Narrow chip/badge wrapping (`"GPU 1"` → `"GPU\n1"`):** Inside narrow shapes (`w < 0.75"`), multi-token strings wrap mid-label and overflow `h = 0.34"`. Widen the pill (`w ≥ 0.90"`, `h ≥ 0.40"`) or shorten the plain-English phrase rather than introducing cryptic abbreviations.
- **Arial missing-glyph tofu boxes (draw tag badges & checkmarks as native shapes!):** macOS/Office `Arial.ttf` lacks `✓` (`\u2713`), `□` (`\u25A1`), `①..⑤`, `∅`, `❏`, and `✕`. **Never embed `✓` or `□` inside Arial text runs!** Draw checkmarks (`drawCheck` via 2 native `line` strokes) and all solid/hollow secrecy & integrity tag badges (`tagUser`, `tagUserInt`, `tagProv`, `tagProvInt` via native `ST.ellipse` / `ST.rect` shapes) as vector primitives. Only use Arial-safe inline text symbols (`×`, `→`, `•`).
- **Right-edge overflow on horizontal bar diagrams:** When drawing proportional bars (such as an OOM bar protruding past capacity or horizontal LoC bars with right-hand value labels), verify `barX + barW + labelW ≤ 9.50"`. Never let a shape's right edge exceed `9.55"` on a `10.0"` canvas.
- **Mixed-format bullet runs in `pptxgenjs`:** When passing an array of text runs (`[{ text: "Lead: ", options: ... }, { text: "body", options: ... }]`), put `bullet: true` **only on the first run** of each bullet paragraph and `breakLine: true` **only on the last run** of each paragraph (omitting `breakLine` on the final paragraph). Putting `bullet: true` on every run fragments one bullet into multiple lines.

## Native Charts, SVG Preview & Theme Binding

- **Always run `apply_theme.js` after `pres.writeFile()`:** `pptxgenjs` writes a generic default theme XML unless post-processed with `applyTheme(OUT_FILE, THEME)`. Use `+mn-lt` for chart axis/legend/data-label font faces so charts inherit the presentation's body font cleanly in PowerPoint and Keynote.
- **Baseline vs. focal chart colours:** Always assign muted gray (`#94A3B8`) to baseline series and primary semantic blue (`#2563EB` / `#1F4E79`) to your system's series. Set explicit `valAxisMaxVal` ~`15–20%` above the tallest bar so `showValue: true` data labels and on-chart callout badges never collide with the top legend (`legendPos: "t"`). Always rescale the Y-axis dynamically whenever a hardware tier is added or removed.
- **Chart width vs. right-hand KPI card:** Leave at least `0.30"` horizontal whitespace between a chart frame (`x: 0.50, w: 6.25` → right edge `6.75"`) and a right-hand KPI callout card (`x: 7.05, w: 2.40`).
- **`pptx_to_svg.py -o <out_dir>` auto-creates `<out_dir>/svg/`:** Pass `-o qa/inspect/Deck_native` (NOT `-o qa/inspect/Deck_native/svg`!). Passing the `svg/` subdirectory nests output under `svg/svg/` and leaves stale SVGs in `svg/`.
- **`storyboard_notes.json` schema for live HTML previews:** `talk speech storyboard.md --export-notes qa/storyboard_notes.json` exports a dict keyed by string slide index (`"1"`, `"2"`, ...) whose spoken script lives under `notes_data[str(idx)]["text"]` (NOT `"notes"` or `"say"`). Assert `all(len(s["notes"]) > 10 for s in slides_arr)` before writing the HTML preview so speaker notes are never silently blank.

## Speaker Notes & Fast Iteration

- **Never hardcode duplicate speaker notes inside JS when `storyboard.md` exists:** Run `talk speech storyboard.md` first and load `qa/storyboard_notes.json` by slide index so `storyboard.md` remains the single source of truth for timing and spoken wording.
- **Use slice inspection (`talk inspect Deck.pptx --slides 7-8`)** while fixing layout coordinates on specific slides; run full `talk inspect` + `talk joins` once all edits in the round are in place.
