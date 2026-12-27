# Systems Paper Slides & Explainer Video Plugin (`v1.9.1`)

An Antigravity plugin bundling five complementary skills for turning computer systems, ML-systems, networking, architecture, and systems-security papers (SOSP, OSDI, NSDI, ASPLOS, EuroSys, SIGCOMM, FAST, ATC, MLSys, NDSS, USENIX Security, IEEE S&P) into **airy, 100% natively editable PowerPoint / Keynote talks (with live interactive SVG previews) and narrated Manim explainer videos**.

## Bundled Skills

1. **`top-systems-talk`** *(Primary skill & CLI `scripts/talk` for CS systems & security talks)*
   - Synthesizes empirical patterns from 10 real SOSP, OSDI, NSDI, ASPLOS, and NDSS slide decks (`Murakkab`, `LithOS`, `JITServe`, `RLBoost`, `Cinnamon`, `vLLM`, `ACE`, `IsolateGPT`), `explainer-video`'s storyboard-first pipeline, and **39 iterative refinement rounds distilled from a full 66-slide production conference deck**:
     - **Storyboard & Speech Budget First (`talk speech`):** Writes spoken narration + `[visual beat]` lines first, checks part/total speaking duration against the slot target, and exports `storyboard_notes.json` so prose lives in speaker notes rather than crowding slides.
     - **100% Natively Editable Murakkab-Style Progressive Slides (`60–70` slides, `0` flattened PNGs):** Strictly monotonic builds (`only show more, never less`), zero unexplained abbreviations, strict terminology consistency, 2-over-1 entity/threat triangles, exact `1 → 2 → 3` Overview → Deep-Dive → Synthesis → Summary mirroring, enclosing Monitor boundaries with external leak targets, plain-English numbered single-line steps, and reviewer-proof non-conflated evaluation headlines.
     - **480p/180-DPI Visual QA (`talk inspect`), Live SVG HTML Preview & Versioning (`talk archive`):** Validates OOXML schema, converts native `.pptx` via `pptx_to_svg.py` into a self-contained interactive HTML slide viewer synced with speaker notes, checks wraps/overlaps/joins, and archives rounds cleanly.
2. **`explainer-video`** *(Narrated Manim animations with offline Kokoro TTS & frame review)*
   - Full `scripts/video` workflow (`setup`, `render`, `still`, `speech`, `inspect`, `joins`, `finish`, `figure`) for animated research explainers sharing the same `talk-project.toml` / `explainer-video.toml` semantic palette and TikZ figures.
3. **`academic-pptx`** *(from [Gabberflast/academic-pptx-skill](https://github.com/Gabberflast/academic-pptx-skill), MIT License)*
   - General academic presentation guidance for broader non-systems research, thesis defense, and grant talks.
4. **`pptx`** *(from [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/pptx), Apache 2.0 License)*
   - Official OOXML / `pptxgenjs` / `python-pptx` toolkit (`apply_theme.js`, `validate.py`, `slide_text.py`).
5. **`ppt-master`** *(from [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master), MIT License)*
   - SVG-to-DrawingML editable shapes, templates, and native PowerPoint diagram builders.
