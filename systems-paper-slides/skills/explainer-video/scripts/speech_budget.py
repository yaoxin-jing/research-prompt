"""How long a storyboard's narration takes to speak, part by part, before anything is built.

    video speech STORYBOARD.md                    # estimate from word counts
    video speech STORYBOARD.md --target 6m        # and compare with a target length
    video speech STORYBOARD.md --measure          # synthesise every line (offline, cached) and time it

The storyboard is Markdown. Each part is a heading of any level below the title (``### 4. A
checkpoint stalls training``) with narration under it; a budget for the part may close the
heading in parentheses or brackets, alone or among notes: ``(45 s)``, ``[~45 s]``,
``(builder A, ~1.5 min)``. Each narration line is a list item whose text opens with
a double quote, after an optional line number: ``- 4.2 "Six cells do not fit..."``. A line may wrap
onto the following lines. Quotes elsewhere (notes, titles) are not narration.

The estimate is words / (2.5 words per second x the voice's speed), plus the pause every line
gets (the lead before it and the gap after it). ``--measure`` synthesises each line with the
project's voice into ``<out>/audio``, the same cache renders read, so the later renders reuse it.
The video adds animation time beyond the speech only where a line's animations overrun.

Prints one row per part (lines, words, seconds, budget) and the total, and exits with status 1
when a part or the whole is over its budget by more than 10%.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from project import setting

WORDS_PER_SECOND = 2.5  # Kokoro at speed 1.0, measured over several videos
PAUSE_S = 0.25 + 0.35   # VoiceScene.lead before a line, VoiceScene.gap after it
HEADING = re.compile(r"^#{2,6}[ \t]+(.+?)[ \t]*$", re.M)
TRAILER = re.compile(r"[\[(]([^\[\]()]*)[\])]\s*$")  # the heading's closing (...) or [...]
AMOUNT = re.compile(r"~?\s*(\d+(?:\.\d+)?)\s*(s|sec|seconds|m|min|minutes)\b")
LINE = re.compile(r"^[ \t]*[-*][ \t]+(?:[\w.]+[ \t]+)?[\"“]([^\"”]+)[\"”]", re.M)
WORD = re.compile(r"[\w'’-]+")


def seconds_of(amount: str, unit: str) -> float:
    return float(amount) * (60 if unit.startswith("m") else 1)


def parse_target(text: str) -> float:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(s|m|min)?", text.strip())
    if not m:
        raise SystemExit(f"--target: {text!r} is not a length such as 360, 360s or 6m")
    return seconds_of(m.group(1), m.group(2) or "s")


def parts(markdown: str) -> list[tuple[str, float | None, list[str]]]:
    """(heading, budget in seconds or None, narration lines) per part, in order."""
    heads = list(HEADING.finditer(markdown))
    found = []
    for i, head in enumerate(heads):
        body = markdown[head.end(): heads[i + 1].start() if i + 1 < len(heads) else len(markdown)]
        lines = [" ".join(m.group(1).split()) for m in LINE.finditer(body)]
        if not lines:
            continue
        title, budget = head.group(1), None
        if (trailer := TRAILER.search(title)) and (amount := AMOUNT.search(trailer.group(1))):
            budget = seconds_of(*amount.groups())
            title = title[: trailer.start()].rstrip()
        found.append((title, budget, lines))
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("storyboard", type=Path)
    parser.add_argument("--target", help="the whole video's target length, as 360, 360s or 6m")
    parser.add_argument("--measure", action="store_true", help="synthesise each line and use its real length")
    args = parser.parse_args()

    found = parts(args.storyboard.read_text())
    if not found:
        raise SystemExit("no narration found: parts are '## ' headings, lines are list items opening with a quote")
    speed = float(setting("voice", "speed", 1.0, "EXPLAINER_VIDEO_SPEED"))
    speak = None
    if args.measure:
        from explainer_video import speak  # imports Manim: slower, and needs the venv

    rows, over, total, total_words = [], False, 0.0, 0
    for title, budget, lines in found:
        words = sum(len(WORD.findall(line)) for line in lines)
        if speak:
            spoken = sum(speak(line)[1] for line in lines)
        else:
            spoken = words / (WORDS_PER_SECOND * speed)
        seconds = spoken + PAUSE_S * len(lines)
        total, total_words = total + seconds, total_words + words
        flag = ""
        if budget is not None and seconds > budget * 1.1:
            flag, over = f"  over by {seconds - budget:.0f} s", True
        rows.append((title[:58], len(lines), words, seconds, budget, flag))

    width = max(len(r[0]) for r in rows)
    print(f"{'part':<{width}}  lines  words  speech   budget")
    for title, n, words, seconds, budget, flag in rows:
        shown_budget = f"{budget:6.0f} s" if budget is not None else "      -"
        print(f"{title:<{width}}  {n:5d}  {words:5d}  {seconds:5.0f} s  {shown_budget}{flag}")
    line = f"total: {total_words} words, {total // 60:.0f}:{total % 60:02.0f} of speech ({'measured' if speak else 'estimated'})"
    if args.target:
        target = parse_target(args.target)
        line += f"; target {target // 60:.0f}:{target % 60:02.0f}"
        if total > target * 1.1:
            line += f", over by {total - target:.0f} s: cut words before building"
            over = True
    print(line)
    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
