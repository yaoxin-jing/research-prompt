# Storyboard

Plan the explanation before any code. Most bad explainers are a good diagram
narrated too fast, or a correct script with nothing on screen that matches it.

## Should this be a video?

Animate when the idea unfolds over time or changes state: a closure spreading
from a source, a schedule filling in, a plan running step by step, before and
after. If the idea is one labelled picture the viewer should study, it is a
figure, not a video. A rule of thumb: if you would explain it with
"first X, then Y, then Z", animate it; if you would point at parts of one
picture, draw it.

## The four decisions

1. **Visual thesis.** One sentence the viewer should leave with. For an
   explainer of a recovery planner: "After a failure, the system restarts from
   the latest point every piece of state can still reach, found by following
   the recovery actions that remain." Every part must serve it.
2. **Audience.** Default: a reader of the venue the work targets (for a
   systems paper, a systems-conference reader) who has not read the work. They know
   the field's basics. Define anything project-specific on screen when it first
   matters, in the project's own words.
3. **Misconception or question.** What does the viewer believe or ask before
   watching? ("Recovery means restoring the last checkpoint.") The video's
   payoff answers it.
4. **The "aha".** The single moment the idea clicks (in a recovery-graph
   video, an action firing only once every one of its inputs is reachable). Give it the
   slowest beat and a pause after it.

## Arc

Scale to the target length. For a 3 to 5 minute explainer of one contribution:

| Part | Share | Job |
|---|---|---|
| Problem | 15% | A concrete failure or cost, with the running example |
| Idea | 15% | The abstraction, introduced on the example |
| Mechanism | 40% | The steps, each shown acting on the example |
| Payoff | 15% | The result the mechanism buys (the line, the schedule, the speed-up) |
| Generalise | 15% | Why it is reusable: what changes and what stays the same |

Skip related work (one sentence at most), implementation details unless they
are the contribution, ablations and full proofs. Expand the core insight and
the before/after.

Each part proves one thing. A part that needs two ideas is two parts.

## Time budget

The narration sets a video's length: animations fill the lines, and only an
overrun adds to them. So the length is decided when the narration is written,
and it is cheapest to fix there.

- Agree a target length with the user before writing, and split it into a
  budget per part. Content the user adds in feedback comes with a cost; say so
  and say what you would cut to pay for it.
- Write the storyboard so the tool can read it: each part a heading with its
  budget at the end, each narration line a list item opening with a quote.

  ```
  ### 4. A checkpoint stalls training (~45 s)
  - 4.1 "Training leaves gaps in the network's use: the slack."  [lane fills]
  - 4.2 "A checkpoint of all state is too big for them."          [burst lands]
  ```

- Run `video speech storyboard.md --target 6m` after every narration change.
  It prints each part's speech time against its budget (the estimate lands
  within a few seconds of the rendered part; `--measure` synthesises the
  lines for an exact figure and warms the narration cache). Cut words until
  it passes, then build.
- Quoted wording from the user is kept; the cut comes from your own lines.

## Narration

Write every spoken line before any code. If you cannot narrate it, the
explanation is not ready.

- One line is one `voice()` block and one subtitle. Aim for 15 to 35 words
  (6 to 14 s at Kokoro's 2.5 words a second).
- Mark the beat: what appears or changes on screen while the line is spoken.
  A beat is one `play()` or a small group of simultaneous animations.

```
"Take the optimiser step."                         [worker 1's 5 pulses]
"To rebuild its state at five, you need its state  [4 pulses, then g4 pulses]
 at four, and the gradients of iteration four."
"So this edge has two tails and one head."         [tails draw, head draws]
```

- See, then hear: the visual appears just before its words. `VoiceScene.lead`
  does this for the first visual in a block; order later beats the same way.
- Speak numbers the way a person would ("six, four") and pass the written
  form as `subtitle=`. Name symbols ("top", not "⊤").
- Write for the ear: short sentences, the subject first, no parentheses, no
  semicolons. Read each line aloud in your head at speaking pace.
- Follow the project's writing rules (`AGENTS.md`, `CLAUDE.md`) here too: no
  throat-clearing, no summary sentence that repeats the last one.
- **Walk one concrete instance before naming the abstraction.** For a graph, a
  plan or a schedule, narrate one case element by element, saying what each
  element means, then give the general rule. Not "each mechanism offers
  recovery actions", but "green can be restored to iteration 4 from a
  snapshot, which needs no input, shown as top; iteration 5 is then reached
  by replaying the gradient of 4". The viewer can then read the rest of the
  picture alone.
- **Use the precise term, not a friendly paraphrase.** A loose phrase that is
  subtly wrong ("nothing waits" for "asynchronous, in the background") is
  worse than the technical word, which the video can define. Check every
  line's claim against the sources as strictly as on-screen text.
- **Say what a word means the first time it carries weight** ("state", "the
  slack", "a recovery point"), in one clause, on the picture that shows it.

## Shot list for the hard parts

For each part that is not obvious, write: viewer question → visible action →
insight → rough duration. Design the hardest transition first.

- **Correspondence:** keep an object recognisable as its role changes: same
  colour, same label, same position where possible. Transform an established
  diagram rather than clearing and redrawing it.
- **Consequence:** hold the result long enough to see why the action mattered.
  On repetitions, show one in full and speed up the rest.
- **Resolution:** answer the opening question in the objects themselves; the
  closing summary only reinforces it.
- **Mechanism:** show the cause and its consequence as separate beats. A
  labelled object plus a sentence about what it does can still omit the
  interaction that matters.
- **Problem first, then the naive way failing, then the mechanism.** Each
  mechanism earns its place: show why it is needed (what goes wrong at scale,
  what a failure costs) before what it is. Then show the obvious approach
  failing on screen, and the mechanism side by side with it ("together" next
  to "staggered", the pessimistic window before the optimistic one). A
  measured result without its "why it matters" first is a number without a
  question.
- **Check each beat against the source's example.** A beat must be something
  the example can show. If the user asks for one it cannot (comparing
  alternatives where the example has a single path), raise it at storyboard
  time with the choices: extend the example, or show less.

## Continuity: one thing flows into the next

A video that wipes the screen between parts reads as a slide deck. Plan the
joins before the parts:

- **Carry something across every join.** Each part hands the next one an
  object the viewer already knows: a component, a diagram, a row of state, a
  formula. The next part starts by doing something to it (zooming into it,
  unfolding it, moving it aside as the anchor for what comes next). Write the
  hand-off into the storyboard: "P3 ends on the two GPUs; P4 zooms into their
  network link".
- **Wipe almost never.** A full clear is for a real change of subject, at most
  two or three times in a long video, and even then a persistent element (the
  title, a running formula, a map of the system) stays.
- **Prefer camera moves and transforms to cuts and cross-fades.** Zoom into
  the part of the picture the next idea lives in; zoom back out to the same
  picture when it is done, so the viewer always knows where they are. Never
  switch to an unrelated view to make a point that could be made on the
  diagram already on screen.
- **A running anchor for long videos.** If the whole video optimises the terms
  of one formula or walks one map, keep it small in a corner for the whole
  video and point at the term or region each part is about.
- **Introduce before use.** A term (a mechanism's name, a component) is
  defined on screen before any part relies on it. A part that needs an idea
  from later in the story is in the wrong place: reorder the story, or give an
  overview of the contributions early and return to each.

## Titles say the point

Every part carries a short title in the top-left corner, in the same place and
size for the whole video. The title states the part's claim, the way a good
slide title does: "A checkpoint burst stalls training", not "Background" or
"The slack problem". It changes (cross-fade in place) when the claim changes,
and it never overlaps content: reserve its band in the layout.

## Explaining a research contribution

- Start from the problem the work's introduction states, on its running
  example, not from the system's name. State the idea before the name.
- **Give the map before the details.** After the idea, show the system's
  overview (its contributions, numbered, on its overview figure) early, then
  zoom into each in turn and back out to the map. Introduce components by
  role and together (the parts that make up a control plane, at once), not
  one by one as each is first needed.
- Introduce the abstraction on the example, then the mechanism that uses it,
  then the payoff. Keep the distinctions the project's framing draws.
- Numbers on screen follow the project's rules: the same value and unit as
  its text (in a paper, its results macros), from a cited or measured source. Illustrative quantities (bar widths,
  timings) carry no numbers and go in the simplifications list.
