# Manim pitfalls

Manim Community 0.22, Cairo renderer, in `$EXPLAINER_VIDEO_HOME/venv` (by default `~/.cache/explainer-video/venv`). Each item
is a failure seen in practice, with its fix.

## Layering

- **Animating part of a group re-adds that part on top.** `group[0].animate...`
  leaves the circle drawn over its own label: lit graph nodes lost their
  numbers this way. Give layers fixed `z_index` values instead of relying on order:
  node bodies 2, their labels 3, badges 4 and 5, edges and bars 0.
- **Later objects cover earlier ones.** Highlight columns and span bars drawn
  after the nodes tinted or hid them. Keep backgrounds at `z_index` 0 and
  content above.

- `Indicate(box, color=...)` recolours fill as well as stroke, so a white box
  with a label turns solid and hides the label. Flash a box with
  `Circumscribe(box[0], color=...)`, or `Indicate` only its text.

## Groups

- `VGroup` takes only VMobjects. `VGroup(*self.mobjects)` raises a TypeError;
  use `Group` for mixed content.
- `set_opacity(1)` also sets the fill of outline-only shapes (frames, lines)
  to opaque. Dim context with `.animate.fade(0.8)` after `save_state()`, and
  bring it back with `Restore(...)`; restore only before changing colours you
  want to keep. Recolour a chosen edge with explicit `set_stroke(..., opacity=1)`.
- `Group(...).animate.set_opacity(...)` can silently do nothing. To clear the
  screen, `self.play(*[FadeOut(m) for m in self.mobjects])`.
- Never animate a mobject that has not been added. Add or create it first.
- Chain changes on one mobject in one `.animate` (`m.animate.shift(...).set_color(...)`),
  not two `.animate` calls in one `play`.
- `Transform(a, b)` keeps `a` on screen (keep animating `a`);
  `ReplacementTransform(a, b)` swaps in `b`. Replacing text: transform or fade
  the old one; never `Write` the new one on top.

## Text

- A label anchored by its centre grows both ways when its text changes ("wave
  4: nothing new" ran off the left edge). Anchor by an edge with
  `align_to(point, LEFT)`, or `fit_width()` it.
- Multi-line `Text` blocks placed with `move_to` look ragged next to each
  other. Align the blocks by an edge.
- Pango kerning can look loose at small sizes; Inter rendered cleanly at 18 and
  above. Check text at 480p in the inspection sheets.
- Raw strings for `MathTex`: `MathTex(r"\top")`. `"\t"` and `"\f"` are escapes.

## Arrows

- `CurvedArrow(start, end, angle=a)` bows to the left of the direction of
  travel for positive `a` (right to left with `a > 0` bows up).
- Short arrows lose their shaft to the tip. Set `tip_length` and
  `max_tip_length_to_length_ratio`, or lengthen the arrow by moving its
  junction.
- Compute endpoints on node boundaries (`toward(centre, other, r)`), with
  `buff=0`, so arrows touch circles exactly.

## Config and output

- `config.frame_rate = 30` in `explainer_video.py` overrides the `-q` flags'
  frame rate: `-ql` renders 480p30 and `-qh` 1080p30. Output folders follow
  (`480p30/`, `1080p30/`).
- `video render` passes `--media_dir <out>`, which keeps renders inside the
  project's ignored output folder. Plain `manim` needs the same flag and
  `PYTHONPATH` set to the skill's `scripts/`.
- Manim caches each animation by hash in `partial_movie_files/`. After a fix,
  unchanged animations are reused, so a re-render can take under a minute.
  Changing a narration line changes everything after it.
- `add_subcaption` writes `<Scene>.srt` beside the video; `video finish`
  muxes it in.

## Speech

- Kokoro (`kokoro-onnx`) runs on the CPU, about 5 s per line on first use, then
  from the cache in `<out>/audio`.
- Voices: `af_heart` (default, American, the best-rated), `bf_emma` (British).
  Set `[voice] voice` in `explainer-video.toml` (or `EXPLAINER_VIDEO_VOICE`);
  British voices switch the language to `en-gb`.
- Spell out what Kokoro might misread: "S R G", "six, four", "top". Show the
  written form with `subtitle=`.

## Sound

- **Manim drops a sound added just after an animation it took from its render
  cache**, without an error: the renderer's skip flag stays set until the next
  `play`. A re-render after a small change then loses narration lines, and the
  picture looks right. `VoiceScene.add_sound` works around it, and
  `finish_video.py` stops when a line in a scene's timing report is not in its
  audio. Never add sounds with Manim's own `Scene.add_sound`.
- **A cached re-render can drift its sound against its picture.** Manim's
  clock advances by the frames written for an animation it renders, and by the
  exact duration for one it takes from its cache. `VoiceScene.play` and `wait`
  round durations to whole frames so the two agree; `finish_video.py` compares
  the clock with the picture's length and stops if they differ.
- **Scenes joined as they are play later scenes' sound early.** Manim ends a
  scene's audio at its last sound, before the picture ends. `finish_video.py`
  pads each scene's audio to its picture before joining.
- Effects come from the CC0 Wyzowl SFX Kit (`$EXPLAINER_VIDEO_HOME/sfx`, by default `~/.cache/explainer-video/sfx`; names
  in its `catalogue.md`): `self.play(..., sound=NAME)` puts a sound on its sync
  point (a whoosh on the middle of the move, a build-up on its end). Use them
  sparingly: soft air (`swish-soft`, the soft whooshes) on a change of stage
  and on a few large moves, about one every ten seconds. A fuller set (pops, ticks, typing,
  marimba notes, success and error chimes, 102 cues in under five minutes) was
  judged informal and childish for a research audience. Keep the kit's levels: they
  sit under the narration. `[voice] sfx = false` or `EXPLAINER_VIDEO_SFX=0`
  renders without effects.
- Claude cannot hear the mix. Check it by measurement (each narration line
  present, loudness, no clipping) and say so in the report.

## Rendering

- A 4-minute video renders in about 1 minute at 480p from a warm cache and
  about 10 minutes at 1080p.
- **Render time is frames × paths, on one core.** Every frame redraws every path on the
  stage, in Python, whether it moved or not and whether it is in the frame or not: a scene
  with an imported figure of a few thousand paths renders several times slower than a scene
  of native shapes. Remove what is out of sight during long close-ups. Manim's render cache
  rarely helps scenes with updaters. To go faster, render less (`video still`,
  `video render --lines`) and render scenes side by side (`video render-all`).
- **The end state of the last animation is never drawn.** Manim renders an animation's frames
  at alpha 0 up to just below 1; the finished state appears only in the next frame something
  renders. A scene that ends on `play()` ends one step short, so a join to the next scene
  jumps. End every scene that feeds a join with `self.wait(1 / config.frame_rate)` (or longer).
- **Parallel renders share files.** Manim reads each SVG through a copy `<name>_.svg` written next
  to it and then deleted, so two renders using the same figure or formula used to fail with
  `FileNotFoundError`. `explainer_video` gives each process its own copy and `tikz_figure` writes
  its cache by rename. A new shared file (a cache a scene writes itself) needs the same care.
- A render that takes far longer than its CPU time has stalled (one stood
  still for an hour while the machine slept). Run long renders in the
  background and compare wall time with CPU time.
- Downloads (setup) need network access; rendering does not.
