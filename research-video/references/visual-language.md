# Visual language

Videos follow the project's figures: same palette, same meanings, same shapes.
A viewer who has seen the figure should recognise the video's objects.

## Colour

- Take colours from `colour("Name")` (`explainer_video.py`), by the names the
  project's figures use (its LaTeX names when `explainer-video.toml` names a
  palette preamble), never as hex literals in scenes. The video then follows
  palette changes. Without a project palette, use the built-in plain names
  (`blue`, `orange`, `green`, `purple`).
- Colour by meaning. Keep a meaning for the whole video and match the
  project's figures where they assign one: if the figures draw optimiser state
  green, gradients blue and failures red, every scene does, by the palette's
  names for those colours.
- Neutral roles: `INK` for text and active edges, `GREY` for inactive edges,
  notes and ghosts, `PALE` for neutral fills (`[roles]` maps them to palette
  names).
  One accent for "what the narration is pointing at" (a highlight colour the
  palette defines); use it only for that.
- Labels carry every role. Colour reinforces a label; it never replaces one
  (greyscale-safe, as in the figures).
- White background, like the printed figures. Do not import dark
  3Blue1Brown palettes.

## Type

- Prose: `label()` (the project's screen font, Inter by default; `MIN_SIZE` 18). Sizes: title
  44, heading 30 to 36, body 24 to 26, labels and notes 18 to 20.
- Maths and symbols: `MathTex` (⊤, g₄, (6, 4)). Raw strings for LaTeX.
- On-screen text is short: labels and at most two lines of summary. The
  narration carries the sentences; never put a paragraph on screen.

## Shapes, matching the figures

- Reuse the figure's notation for the same concept: if the figure draws
  versions as circles labelled by their iteration and edges as flows (arrows
  from source to target), so does the video.
- An edge with several inputs: the tails meet at a small junction dot, one
  arrow leaves it.
- Unreachable or lost things: dashed grey outline (a ghost); a failure takes a
  cross in `FAILURE`.
- One size per kind of node, one line width per kind of edge, as in the
  project's figure rules.

## Draw the thing, not a box for it

The weakest scenes are grey rectangles with a red mark and a label. If the
narration is about a GPU, a node, a rack, a link, a buffer or a timeline, draw
something that looks like one (a few strokes are enough: a chip with pins, a
chassis with its GPUs, a pipe with packets moving in it), in the palette, and
let it behave: fill, drain, move, fail. Reserve plain boxes for things that
are abstract in the project's own figures. Before building a part, ask what
its picture would be on a good slide; if the answer is "boxes and labels",
redesign the part.

- Show quantities as quantities: time lost as a length on a timeline, a
  bandwidth gap as two pipes of different widths, a formula's term tied by
  colour or a leader to the part of the picture it measures.
- A formula on screen is explained on the picture: each term takes the colour
  of the thing it measures, or a fine leader joins them.

## Overlaps

- Nothing overlaps anything, including dimmed and fading objects: a label
  placed over a dimmed one is still two labels on top of each other. Fade the
  old one out completely before, or move the new one.
- Check mid-transition frames, not only settled ones: a moving object crossing
  a label, or two cross-fading texts in the same place, is an overlap.
- Things that move along a channel (packets on a link, tokens on an arrow)
  keep their order unless the point is that one overtakes, and then the lane
  it overtakes in is drawn.

## Attention

- One focus at a time. A viewer tracks one or two simultaneous changes.
- Dim, don't delete, what still gives context (opacity about 0.15 to 0.4);
  remove what has served its purpose. Keep the scaffold (axes, row labels)
  quieter than the content.
- Keep about six things actively changing or newly important on screen at
  most. Past that, dim or split the part.
- Introduce one row, one object or one edge kind per beat. Build the diagram
  up; do not reveal it all and then talk over it.
- Spatial anchors stay still while the viewer tracks a change. Move the
  camera or the layout only between parts.

## Layout budget

The frame is 14.2 × 8 units (16:9). Keep content inside x ∈ [−6.9, 6.9],
y ∈ [−3.8, 3.8], arrowheads and labels included.

- Plan rows and columns on a grid with named constants (the example's `X0`,
  `X1`, `Y`, `UNIT`), and compute edge endpoints on node boundaries (`toward()`).
- Anchor long labels by an edge (`align_to(..., LEFT)`), not by their centre,
  or they run off the frame when their text changes.
- Plan motion lanes as well as resting positions: an arc or a moving object
  can collide mid-way even when both ends are clear. Check the midpoint frame.
- Leave room for later beats. A layout that will gain a row or a column later
  reserves it from the start, so nothing has to move when it appears.

## Pacing

- The narration sets the length; animations fill it. A key reveal takes about
  1.5 to 2.5 s of animation, then the rest of its line as a hold.
- Vary tempo: slow for the idea and the "aha", quicker for repetitions and
  recaps.
- Transitions between parts are animated, never cuts, and they keep an object
  on screen: see "Continuity" in [storyboard](storyboard.md). Fade out only what the next part does
  not need.
- Err on the brisk side. A viewer who knows the field is bored by a slow
  repetition long before they are lost by a fast one: show the first of a
  series in full, then speed up. Slow down only for the idea, the "aha" and
  anything the viewer must read.
