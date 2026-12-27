# research-prompt

Reusable agent skills, plugins, and research workflows for top-tier computer systems and security papers.

## Skills & Plugins

| Directory | Description | Version |
|---|---|---|
| [`systems-paper-slides/`](./systems-paper-slides/) | End-to-end conference talk slide & animated explainer plugin for SOSP, OSDI, NSDI, ASPLOS, EuroSys, SIGCOMM, NDSS, USENIX Security, and IEEE S&P. Bundles **`top-systems-talk`** (100% natively editable PowerPoint shapes, Murakkab OSDI '26 airy pure-white progressive style, concise zero-clutter slide rules, storyboard speech budgeting, enclosing security boundaries, reviewer-proof evaluation claims, live SVG HTML preview, and 480p QA), **`explainer-video`** (narrated Manim animations), **`academic-pptx`**, **`pptx`**, and **`ppt-master`**. | `1.9.1` |

---

## Installing `systems-paper-slides`

### Antigravity
Copy or symlink `systems-paper-slides/` into your Antigravity plugins directory:

```bash
cp -R systems-paper-slides ~/.gemini/config/plugins/systems-paper-slides
```

Or link just the flagship slide skill directly:

```bash
ln -s "$PWD/systems-paper-slides/skills/top-systems-talk" ~/.gemini/config/skills/top-systems-talk
```

### Quick CLI Usage (`top-systems-talk`)
```bash
T=~/.gemini/config/plugins/systems-paper-slides/skills/top-systems-talk/scripts/talk
$T palette                             # resolve semantic / LaTeX palette -> qa/palette.json
$T check-storyboard storyboard.md      # validate storyboard structure & visual beats
$T speech storyboard.md --target 13.5m # check spoken budget & export speaker notes JSON
$T inspect Talk_15min.pptx             # OOXML validate + 480p contact sheets + geometry gates
$T joins Talk_15min.pptx               # check visual anchor continuity across slide joins
```

> **Note on `ppt-master` media packs:** To keep this repository lightweight and fast to clone, `ppt-master`'s optional upstream stock icon pack (`templates/icons/`, 12k+ files) and sound effects (`templates/sounds/`) are omitted; all core `ppt-master` scripts (including `pptx_to_svg.py` and `svg_to_pptx`), references, workflows, and deck/brand templates are included.
