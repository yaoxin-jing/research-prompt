# Review

A render that finishes without errors says nothing about whether the video
explains anything. Review the frames, then report honestly what was checked.

## The loop

1. Render a 480p draft of the whole video, or of the part you changed. For one
   beat, `video render --lines A-B` renders only those narration lines, and
   `video still --line N` saves the frame a line ends on in a few seconds.
2. Run `video inspect VIDEO`. With the scene's timing report in `<out>`, it
   samples every narration line twice: just after its first visual and at its
   midpoint, where transitions are under way. Add `--at T` for moments you
   want to check.
3. Read every sheet. For each frame ask:
   - Can I tell at once what to follow, and read its label at 480p?
   - Does what is on screen match the line being spoken at that time?
   - Do text, arrowheads and labels stay clear of each other and of the frame
     edge? Are layers right (labels over fills, highlights behind nodes)?
   - Does a transition show the claimed relationship, without objects jumping
     or false intermediate states?
4. Read the timing report `finish()` printed. A line that overran leaves
   silence; trim its animations or split the line.
5. Fix the most distracting failure first, re-render (the cache makes this
   quick) and inspect again. Higher resolution fixes neither layout nor pacing.
6. Render at 1080p, run `video finish`, and inspect a few frames of the
   final file: the title, the densest state and the closing.

## Before the final render

- [ ] The draft renders without errors, and `finish()` reports no overrun
      line, or only ones you chose.
- [ ] Every claim was checked against its source of truth; the
      simplifications are listed.
- [ ] Colours come from `colour()`, with one meaning each; labels carry every
      role.
- [ ] No text below `MIN_SIZE`; nothing outside the layout budget.
- [ ] Every part has a top-left title that states its claim, and every join
      carries an object across; the screen is fully cleared at most a few
      times.
- [ ] No overlaps in settled or mid-transition frames, dimmed text included.
- [ ] No part is "grey boxes and a red mark": each draws the thing it is about.
- [ ] No picture claims anything false. Check drawings as strictly as words:
      an event placed where it does not happen, a state shown that never
      exists (a "global checkpoint" a design avoids), a mechanism drawn doing
      what the system does not do.
- [ ] Every mechanism is motivated before it is shown, and contrasted with
      the obvious approach on screen.
- [ ] `video speech` passes against the agreed target, or the overrun was
      agreed with the user.
- [ ] Every part ends with an animated transition; the video does not end on
      a frame that cuts mid-animation.
- [ ] `video joins` passes on the final renders: no join jumps.
- [ ] On-screen text and subtitles follow the project's spelling and use its
      terms (`[project]` in `explainer-video.toml`).

## After the final render

- [ ] The file exists and decodes, with the intended duration, 1920×1080, an
      audio stream and a subtitle stream (`video finish` prints these).
- [ ] Sampled frames of the 1080p file look like the draft.
- [ ] The subtitle file has one entry per narration line.
- [ ] The video has one chapter per scene (`ffprobe -show_chapters`), named
      readably, and `<topic>.index.txt` lists every line.

## What to report

- The video and source paths, and the render and finish commands.
- Length, resolution, streams.
- What was verified: which frames or sheets you read, the timing report.
- What was not: Claude cannot hear the narration or watch playback, so
  pronunciation, voice quality and the feel of the pacing are the user's to check.
- The simplifications relative to the sources, and any open content question.
- After a feedback round, go through the user's items one by one: done, done
  differently (and why), not done (and what would unblock it). Items that need
  the user's decision come first.
- The length against the target, and where the time went if it is over.
- Keep the report short, result first.
