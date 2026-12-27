# research-prompt

A clean, modular collection of reusable AI agent skills for computer systems & security research. Each top-level directory is an independent, self-contained skill designed to avoid trigger overlap.

## Skills

| Skill | Trigger / Use Case | Summary |
|---|---|---|
| [`top-systems-talk/`](top-systems-talk/) | **Conference & seminar slides (`.pptx`)** | End-to-end top-tier systems & security conference slide workflow (SOSP, OSDI, NSDI, ASPLOS, EuroSys, SIGCOMM, FAST, ATC, NDSS, USENIX Security, IEEE S&P). Follows the high-level Murakkab (OSDI '26) progressive-annotation blueprint (`60–70` airy white slides for 15-min talks, `10–20` words/slide median, 100% natively editable `pptxgenjs` shapes/charts, zero flattened diagram PNGs). Bundles theme post-processing (`apply_theme.js`), OOXML schema validation (`office/validate.py`), pure-Python `.pptx` → SVG conversion (`pptx_to_svg.py`), speech budgeting, 480p contact-sheet QA, and join continuity checks. |
| [`research-video/`](research-video/) | **Narrated Manim research videos (`.mp4`)** | Narrated, animated research explainer videos ("3Blue1Brown-style" paper/system walkthroughs) built with Manim, offline Kokoro TTS voiceover (safe for unpublished double-blind papers), synchronized subtitles, project palette/TikZ integration, and a frame-by-frame review loop. |
| [`fellowship-proposal/`](fellowship-proposal/) | **PhD fellowship proposals (`.tex` / `.pdf`)** | End-to-end CS systems & security PhD fellowship proposal workflow (Google, Apple, Meta, NVIDIA, NSF GRFP, MSR, Jane Street, Nebius) covering compliance matrices, causal motivation & `1 → 2 → 3` pillar mirroring, strict component/actor terminology consistency, enclosing security-boundary figures, domain rubrics, proposal-mode academic humanization, LaTeX templates, and automated linting/page-limit/PNG inspection (`scripts/proposal`). |

## Install in Antigravity

Clone this repository anywhere convenient (for example `~/research-prompt`) and symlink the skills you want into `~/.gemini/config/skills/`:

```bash
git clone https://github.com/yaoxin-jing/research-prompt.git ~/research-prompt
mkdir -p ~/.gemini/config/skills
ln -sfn ~/research-prompt/top-systems-talk    ~/.gemini/config/skills/top-systems-talk
ln -sfn ~/research-prompt/research-video      ~/.gemini/config/skills/research-video
ln -sfn ~/research-prompt/fellowship-proposal ~/.gemini/config/skills/fellowship-proposal
```

Updating all installed skills later is simply:

```bash
cd ~/research-prompt && git pull
```

### Quick Verification

```bash
# Conference slides CLI
T=~/.gemini/config/skills/top-systems-talk/scripts/talk
$T help

# Research video CLI
V=~/.gemini/config/skills/research-video/scripts/video
$V help

# Fellowship proposal CLI
P=~/.gemini/config/skills/fellowship-proposal/scripts/proposal
$P help
```

## Adding Future Skills

Add each new research skill (e.g., paper writing, rebuttal drafting, artifact evaluation, experiment plotting) as its own top-level directory `<skill-name>/` containing a `SKILL.md` with YAML frontmatter (`name` and concise, non-overlapping `description`), then symlink it into `~/.gemini/config/skills/<skill-name>`.

## Credits & Licenses

- `top-systems-talk` bundles minimal OOXML helper modules from [`anthropics/skills`](https://github.com/anthropics/skills) (`apply_theme.js` and `office/` OOXML validator, Apache-2.0); see [`top-systems-talk/THIRD_PARTY_NOTICES.md`](top-systems-talk/THIRD_PARTY_NOTICES.md).
- `research-video` is packaged from the `explainer-video` Manim + offline Kokoro workflow.
- `fellowship-proposal` adapts LaTeX templates and humanizer/compliance concepts from MIT-licensed projects; see [`fellowship-proposal/THIRD_PARTY_NOTICES.md`](fellowship-proposal/THIRD_PARTY_NOTICES.md).
