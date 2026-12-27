"""Worked example: why checkpoint frequency is a trade-off. About 20 s.

Shows the skill's conventions in a small scene: one method per part of the arc, one ``voice()``
block per narration line with the reveal first, colours from ``colour()`` and the neutral roles,
fixed ``z_index`` layers, dim-then-restore, a named layout grid, an animated ending and ``finish()``.

    video render .claude/skills/explainer-video/examples/checkpoint_cost.py CheckpointCost
    video inspect <out>/videos/checkpoint_cost/480p30/CheckpointCost.mp4

Colours: ``blue`` and ``orange`` are plain names from the built-in palette, so the example runs in
any project. A real scene takes its meanings from the project's palette, matching its figures
(for example ``colour("StateFill")``, a name the figures' LaTeX palette defines).
"""

from __future__ import annotations

from manim import DOWN, LEFT, RIGHT, Circumscribe, Create, Cross, FadeIn, FadeOut, Line, Rectangle, Restore, VGroup

from explainer_video import FAILURE, GREY, INK, PALE, VoiceScene, colour, label

WORK = colour("blue")  # work that counts
SAVE = colour("orange")  # time spent writing a checkpoint

# Layout: one timeline across the frame, inside the x and y budget.
X0, X1, Y = -6.0, 6.0, 0.4
UNIT = (X1 - X0) / 12  # twelve slots of work


def slot(start: float, length: float, fill: str, z: int = 1) -> Rectangle:
    box = Rectangle(width=length * UNIT, height=0.7, fill_color=fill, fill_opacity=1, stroke_color=INK, stroke_width=1.5)
    box.move_to([X0 + (start + length / 2) * UNIT, Y, 0]).set_z_index(z)
    return box


class CheckpointCost(VoiceScene):
    def construct(self):
        self.problem()
        self.trade_off()
        self.finish()

    def problem(self):
        axis = Line([X0, Y - 0.6, 0], [X1, Y - 0.6, 0], color=GREY).set_z_index(0)
        work = VGroup(*[slot(i, 1, WORK) for i in range(8)])
        with self.voice("A job runs, one step after another.") as seconds:
            self.play(Create(axis), run_time=0.6)
            self.play(FadeIn(work, lag_ratio=0.15), run_time=seconds * 0.6)
        cross = Cross(work[-1], stroke_color=FAILURE, stroke_width=6).set_z_index(4)
        with self.voice("Then a machine fails. Without a checkpoint, every step is lost.") as seconds:
            self.play(FadeIn(cross, scale=1.4), run_time=0.6)
            self.wait(seconds * 0.25)
            self.play(*[box.animate.set_fill(PALE) for box in work], run_time=1.2)
        self.play(FadeOut(cross), FadeOut(work), run_time=0.6)  # the axis stays: a spatial anchor

    def trade_off(self):
        saves = [slot(2, 0.5, SAVE), slot(4.5, 0.5, SAVE)]
        row = VGroup(slot(0, 1, WORK), slot(1, 1, WORK), saves[0], slot(2.5, 1, WORK), slot(3.5, 1, WORK),
                     saves[1], slot(5, 1, WORK), slot(6, 1, WORK))
        key = VGroup(label("work", fill=WORK), label("checkpoint", fill=SAVE)).arrange(RIGHT, buff=0.6)
        key.to_edge(DOWN, buff=1.2).align_to([X0, 0, 0], LEFT)
        with self.voice("Saving a checkpoint every two steps costs a little time each round.") as seconds:
            self.play(FadeIn(row, lag_ratio=0.1), run_time=seconds * 0.45)
            self.play(FadeIn(key), run_time=0.6)
        row.save_state()
        with self.voice("But a failure now loses at most two steps.") as seconds:
            self.play(row[:6].animate.fade(0.7), run_time=0.8)
            self.wait(seconds * 0.3)
            self.play(Restore(row), run_time=0.8)
        # Rearrange the established row rather than redraw it: each box keeps its colour while it moves
        # (a Transform from blue to orange would pass through grey, a state that means nothing).
        works, extra = [row[i] for i in (0, 1, 3, 4, 6, 7)], [slot(1.5 * i + 1, 0.5, SAVE) for i in (2, 3, 4)]
        with self.voice("Checkpoint after every step and you lose less, but pay on every round.") as seconds:
            self.play(*[box.animate.move_to(slot(1.5 * i, 1, WORK)) for i, box in enumerate(works)],
                      *[box.animate.move_to(slot(1.5 * i + 1, 0.5, SAVE)) for i, box in enumerate(saves)],
                      run_time=seconds * 0.3)
            self.play(FadeIn(VGroup(*extra), lag_ratio=0.2), run_time=seconds * 0.2)
            self.play(*[Circumscribe(box, color=SAVE) for box in saves + extra], run_time=seconds * 0.3)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
