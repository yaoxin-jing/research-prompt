---
name: research-video
description: Make narrated, animated research explainer videos of a paper, thesis, system, or codebase with Manim, in the project's own palette and vocabulary, with offline voiceover, subtitles, and a frame-by-frame review loop. Use when the user asks for a research video, paper explainer video, conference talk video animation, "3Blue1Brown-style" walkthrough, or Manim scene (for example "make a research video explaining our system", "animate how recovery picks a plan", "add voiceover to the animation", or giving feedback on an existing research video). Not for static figures, PowerPoint/Keynote slides (use top-systems-talk), or posters.
---

# Research Explainer Videos

A video here has one job: make one idea from the project feel obvious to someone
who has not read the paper, thesis or code. It is not the text read aloud. The
pipeline: **project setup → sources → storyboard → narration → scenes → draft and
inspect → final → report.** Read the worked example
`examples/checkpoint_cost.py` before writing a scene; it shows the conventions
below in use.

Everything the skill needs travels in this folder: the tools in `scripts/`, the
references, the example and `explainer-video.example.toml`. Install globally by
symlinking this directory into `~/.gemini/config/skills/research-video` (or copy
into a project's `.agents/skills/research-video` or `.claude/skills/research-video`).

## Tools

All tools run through one entry point, from anywhere inside the project:

```bash
V=~/.gemini/config/skills/research-video/scripts/video
$V setup                                        # once per machine
$V render FILE.py Scene                         # 480p draft
$V still --line 4 FILE.py Scene                 # the frame at the end of line 4, as a PNG, in seconds
$V render --lines 4-5 FILE.py Scene             # only narration lines 4 to 5, silent
$V inspect <out>/videos/<file>/480p30/Scene.mp4 # contact sheets to Read
$V render --hq FILE.py Scene                    # 1080p final
$V render-all --hq A.py SceneA B.py SceneB      # several scenes at once, one process each
$V speech storyboard.md --target 6m             # speech length per part, before building
$V joins <file> SceneA SceneB                   # each scene's last frame against the next one's first
$V finish <file> Scene --loudness               # <out>/<file>.mp4: subtitles, chapters, a time index
$V out                                          # print <out>
```

`setup` builds a venv with Manim and Kokoro, Kokoro's model and the CC0 sound kit
in `~/.cache/explainer-video` (`EXPLAINER_VIDEO_HOME`), shared by every project.
It needs network access for the downloads only; renders run offline. It needs
uv, ffmpeg, LaTeX with LuaLaTeX, Cairo and Pango.

Optional, for narration in the user's own voice, or in a language or accent
Kokoro lacks: `$V setup-voice` (about 5 GB) installs an offline voice-cloning
model (Chatterbox Multilingual, set up with its European Portuguese
checkpoint; `--language` picks another of its languages) and a denoiser; `$V record pt|en` records and cleans a
30-second reference, and `$V clone REFERENCE TEXT OUT` speaks a text file in
that voice, offline and sandboxed. The cloned voice is not wired into `speak()`
yet. Recordings stay in `<out>/voice/`, never in git.

## Working fast

Manim draws on one core, and redraws every path on the stage for every frame, so a render costs
frames × paths: a one-minute part takes about a minute at 480p, and several if a large imported
figure is on stage. Most of a build is the loop "change, render, look", so shorten the loop, and
run in parallel whatever does not depend on anything else.

- **Look at a still, not a video, for anything that does not move.** Layout, overlaps, type size,
  colours and what a line ends on: `$V still --line N FILE.py Scene` runs the scene to the end of
  narration line N without drawing it and saves that one frame (about 3 s). Read the PNG it names.
- **Render only the lines you are working on.** `$V render --lines 4-5 FILE.py Scene` skips to
  line 4, renders to the end of line 5 and stops (`5`, `5-` and `-3` also work). The slice is
  silent and is written beside the draft as `Scene-lines-4-5.mp4`, with its own timing report, so
  `inspect` works on it. A full draft is for the end of a round: timing overruns, the joins, and
  the sheets you review before reporting.
- **One scene per part, parts of about a minute.** A change then re-renders one minute, and parts
  can be built and rendered side by side.
- **Render scenes in parallel.** `$V render-all [--hq] FILE.py Scene ...` gives each scene its own
  process (all cores but two by default, `-j N` to change) and prints one line per scene; the full
  output is in `<out>/logs/<Scene>.log`. The 1080p pass then takes as long as the slowest part,
  not the sum of the parts.
- **Build parts in parallel** when the video is long: first fix what the parts share (storyboard,
  shared module, the frames they join on), then give each part to its own agent with a written
  brief, and build some yourself meanwhile. Tell the builders about `still` and `--lines`.
- **Keep the stage light.** Remove what is hidden or far outside the frame during a long close-up
  and add it back before the camera returns: an imported figure can be thousands of paths, and
  they cost the same off screen as on.
- **Do not render to find out what a number is.** Print a position or a size from the scene, or
  save a still, before reaching for a video.

## Contract

- Deliver a scene file `<scenes>/<topic>.py` (subclass `VoiceScene` from
  `explainer_video`) and the video `<out>/<topic>.mp4` with soft subtitles, plus
  its `.srt`. Keep going until the final video exists, or report the exact
  blocker.
- `<out>` (default `previews/video`) must be ignored by git; check, and add it to
  `.git/info/exclude` if it is not. Scene sources are committable; commit only
  when the user asks, following the project's commit rules.
- Narration is synthesised offline (Kokoro). Never send the script to a cloud
  speech service: research projects are often unpublished.
- Report the source and video paths, the render command, what was verified
  (sampled frames, timing report) and what was not (Claude cannot listen to the
  audio or watch playback), and every simplification the video makes relative
  to the sources.

## 0. Project setup (once per project)

Look for `explainer-video.toml` at the project root. If there is none, create
it from `explainer-video.example.toml`, filling what the project tells you:

- **`[project]`**: the spelling convention, the vocabulary file, the sources of
  truth (code, design notes, published papers), and whether the work is
  unpublished. Find them in `AGENTS.md`, `CLAUDE.md` and memory; ask the user only
  for what they do not settle.
- **`[palette]`**: if the figures are LaTeX/TikZ, the preamble line that loads
  their colours and the folders LaTeX searches. LuaLaTeX resolves every colour
  that preamble defines (palette files, `\colorlet` aliases, mixes) to hex,
  cached in `<out>/palette.json`, so `colour("StateFill")` (any name the
  palette defines) matches the figures exactly. Otherwise use `[colours]` with hex codes, or the built-in
  plain names.
- **`[roles]`**: which palette names play ink, text, grey, pale, failure and
  highlight.
- `out` and `scenes`: where renders and scene sources go.

Check it with `$V out` and by importing `colour()` on a name the figures use.

## 1. Get the content right first

- Check every claim against the sources of truth in `[project] sources`, not
  against the prose, which can lag the code. Code and design notes are often
  newer than the paper.
- Use the project's vocabulary on screen and in the narration, and its spelling
  in on-screen text and subtitles.
- Reuse the project's running example and its figure, so the video and the text
  explain the same case.
- List the simplifications as you make them (merged rows, illustrative timings,
  omitted conditions). They go in the report.

## 2. Storyboard before code

Read [storyboard](references/storyboard.md). In short:

1. **Visual thesis**: one sentence the viewer should leave with.
2. **Audience**: a reader of the venue the work targets who has not read it,
   unless the user says otherwise. This sets pacing and how much notation appears.
3. **Arc**: problem → idea → mechanism in steps → payoff → why it generalises.
   Three to seven parts, each proving one thing.
4. **Narration with beats**: write every spoken line first, and mark what
   appears on screen during it. One line is one `voice()` block. Kokoro speaks
   about 2.5 words a second, so a 30-word line is about 12 s.
5. **Joins and titles**: for every part, the object it inherits from the part
   before and hands to the part after, and a top-left title that states the
   part's claim. Parts flow into each other; a full screen wipe is rare.
6. **Shot list for the hardest transition**: design it first. If it needs a
   paragraph of narration to be understood, find a simpler visual action.
7. **Time budget**: agree a target length, give each part a budget in its
   heading, and run `$V speech storyboard.md --target 6m`. The narration sets
   the length (within seconds of the final video), so an overrun is cut here, in
   words, not after the build. Every builder reporting "over target because
   of the narration" means this step was skipped.
8. **Check each requested beat against the source**: a visual the user asks for
   must be something the sources' example can show. If it is not (the example
   lacks the case), say so now and offer the choices, rather than discover it
   while building.

Show the narration, the shot list and the speech total against the target to
the user before building when the video is new or longer than about two
minutes.

## 3. Build the scenes

Read [visual language](references/visual-language.md) before drawing, and
[Manim pitfalls](references/manim-pitfalls.md) before debugging.

```python
from manim import Create, FadeIn
from explainer_video import FAILURE, GREY, INK, VoiceScene, colour, label

STATE = colour("StateFill")  # palette names, never hex literals

class MyExplainer(VoiceScene):
    def construct(self):
        self.problem()
        self.mechanism()
        self.finish()  # writes <out>/MyExplainer-timing.json

    def problem(self):
        with self.voice("When a worker fails, its state is gone.") as seconds:
            self.play(FadeIn(workers), run_time=1.2)
            self.wait(seconds * 0.3)
            self.play(Create(cross), run_time=0.8)
```

`video render` puts `explainer_video` on the path, so scenes import it directly.

- Each `voice()` block speaks its line while its animations play, then waits
  out the rest of the line. Animations shorter than the line are padded;
  longer ones leave silence, which `finish()` reports. Size `run_time`s and
  waits as fractions of `seconds`.
- The audio starts `VoiceScene.lead` (0.25 s) after the block's first visual,
  so the viewer sees a thing just before hearing it named. Put the reveal first
  in the block.
- Pass `subtitle=` when the spoken form differs from what should be read
  ("six, four" spoken, "(6, 4)" shown).
- Sound effects are optional and sparse: `self.play(..., sound=NAME)` with
  soft air sounds on stage changes and large moves only (see "Sound" in
  [Manim pitfalls](references/manim-pitfalls.md)). No pops, clicks, notes or
  chimes: they read as childish to a research audience. Offer the video with
  and without effects.
- Draw the thing itself (a GPU, a rack, a link with packets), not a grey box
  with a label, and never let two objects overlap, even dimmed or mid-fade.
- One method per part of the arc. For videos longer than about five minutes,
  split the parts into separate `VoiceScene` classes so each re-renders alone.
  End one scene on the exact frame the next starts from (build both from the
  same function) and the join is invisible. Do this at every join: do not end
  a part by clearing the screen. End each scene with
  `self.wait(1 / config.frame_rate)`: Manim never draws an animation's end
  state, so a scene that ends on `play()` stops one step short of the frame
  the next scene builds. Name each scene's chapter with its `chapter`
  attribute (the part's title). Manim already caches unchanged animations, so
  re-rendering a single class after a small fix is fast.

## 4. Draft, inspect, fix

```bash
$V render <scenes>/<topic>.py <Scene>
$V inspect <out>/videos/<topic>/480p30/<Scene>.mp4
```

While you work on one beat, use `still` and `render --lines` (see "Working fast")
and render the full draft when the beat is right. `inspect` samples every narration
line twice using the timing report `finish()` wrote. Then Read every `<out>/inspect/<Scene>/sheet-N.png`. Follow
[review](references/review.md): check the settled frames and the transitions,
fix the most distracting failure first, re-render and inspect again. Rendering
without errors is not a visual check.

Long renders can stall if the machine sleeps. Run them in the background and
compare wall time with CPU time if one takes far longer than the last.

## 5. Final render and packaging

```bash
$V render --hq <scenes>/<topic>.py <Scene>      # or render-all --hq for several scenes
$V finish <topic> <Scene> --loudness
```

Before `finish`, run `$V joins <topic> SceneA SceneB ...` on the same scenes:
it compares each scene's true last frame with the next one's first and writes
an image of any join that jumps to `<out>/joins/`. Fix every failing join.

`finish` muxes the subtitles in as a selectable track, makes each scene a
chapter, and writes `<out>/<topic-with-dashes>.mp4`, `.srt` and `.index.txt`
(each narration line's time in the final video, with its scene and line number). Given several scenes (`finish <topic>
SceneA SceneB SceneC`), it joins them in order and shifts their subtitles.
`--loudness` levels the sound to -16 LUFS. It stops if a narration line is
missing from a scene's audio or if a scene's sound and picture differ in
length: Manim can cause both without an error, so do not package around it.
Inspect a few frames of the 1080p file (titles and the densest state) before
reporting.

## 6. Feedback rounds

Feedback on a long video tends to arrive as one long message: a list of
moments, complaints and exact wordings, some about the story's order, some
about single frames. Treat it as a specification.

1. **Keep the previous version.** Before changing anything, copy the finished
   video, its `.srt` and the scene sources to `v<N>/` folders beside them
   (`<out>/v<N>/`, `<scenes>/v<N>/`), so the user can go back without asking.
2. **Turn the message into numbered items**, each assigned to a part of the
   storyboard, and write them into the storyboard under the parts they change.
   Use the user's own words wherever they give them: a rewritten sentence, a
   term, a phrase in capitals is wording to use as given, not a hint.
3. **Find each moment** in `<out>/<topic>.index.txt` ("at 7:20" names the
   scene and line), extract it (`$V inspect VIDEO --at 440`) and look before
   changing code.
4. **General complaints are rules.** "The scenes with grey boxes were the
   worst", "take care of overlaps", "titles should state the point": apply them
   to every part, not only the moment that prompted them, and add them to this
   skill's references if they are not there yet.
5. **Rerun the budget** (`$V speech`) after narration changes: every changed
   line is re-synthesised and shifts every later animation.
6. **Report item by item**: done, done differently (and why), or not done (and
   what would unblock it). Put the items that need the user's decision first.

Change narration text only where needed, and check the timing report again.

## References

| File | Read when |
|---|---|
| [storyboard](references/storyboard.md) | Planning a new video: arc, audience, narration, beats, shot list, research-explainer template |
| [visual language](references/visual-language.md) | Drawing: palette by meaning, type, layout budget, attention, matching the project's figures |
| [Manim pitfalls](references/manim-pitfalls.md) | Debugging: layering, groups, text, arrows, config, sound, render stalls |
| [review](references/review.md) | Inspecting drafts and finals, checklists, what to report |
| `examples/checkpoint_cost.py` | Before writing any scene: a 20-second scene using every convention |

The approach combines ideas from community Manim skills (yusuke710's narration
pipeline and subtitles, Hermes' planning and checklists, awesome-skills' shot
lists and verification discipline, ECC's one-sentence visual thesis) with what
was learned building and revising long research explainers.
