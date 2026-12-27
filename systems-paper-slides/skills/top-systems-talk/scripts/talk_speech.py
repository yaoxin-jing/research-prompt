"""Speech-budget verifier and speaker-notes exporter for conference talk storyboards.

Adapted directly from `explainer-video/scripts/speech_budget.py`. Run BEFORE writing slide code:
narration carries the full sentences so on-screen slides stay sparse (`10–28` words of labels +
claim title). Any timing overrun is cut here in `storyboard.md`, never after building slides.

Format in `storyboard.md`:
    ### 1. Problem on Running Example (~150 s)
    - S2 "Alice wants multi-turn analysis of a private patient chart..." [Alice -> CloudOps -> ModelCo]
    - S3 "Option one shares a single vLLM engine across tenants..."      [Bob + KV leak arrow]

Usage:
    talk speech storyboard.md --target 13.5m
    talk speech storyboard.md --target 13.5m --export-notes qa/storyboard_notes.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from talk_project import OUT, setting, shown

HEADING = re.compile(r"^#{2,6}[ \t]+(.+?)[ \t]*$", re.M)
TRAILER = re.compile(r"[\[(]([^\[\]()]*)[\])]\s*$")
AMOUNT = re.compile(r"~?\s*(\d+(?:\.\d+)?)\s*(s|sec|seconds|m|min|minutes)\b")
# Matches: - S2 "Spoken narration..." [visual beat]  OR  - 1.2 "Spoken narration..." [beat]
ITEM = re.compile(
    r"^[ \t]*[-*][ \t]+(?:(?P<id>S?\d+(?:\.\d+)?)[ \t]+)?[\"“](?P<quote>[^\"”]+)[\"”](?:[ \t]*\[(?P<beat>[^\]\n]+)\])?",
    re.M,
)
WORD = re.compile(r"[\w'’×+-]+")


def seconds_of(amount: str, unit: str) -> float:
    return float(amount) * (60.0 if unit.startswith("m") else 1.0)


def parse_target(text: str) -> float:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(s|sec|m|min)?", text.strip())
    if not m:
        raise SystemExit(f"--target: {text!r} is not a duration like 810s or 13.5m")
    return seconds_of(m.group(1), m.group(2) or "s")


def parse_storyboard(markdown: str) -> list[tuple[str, float | None, list[dict]]]:
    heads = list(HEADING.finditer(markdown))
    found = []
    auto_slide = 1
    for i, head in enumerate(heads):
        body = markdown[head.end(): heads[i + 1].start() if i + 1 < len(heads) else len(markdown)]
        entries = []
        for m in ITEM.finditer(body):
            raw_id = (m.group("id") or "").strip()
            slide_num = None
            if raw_id.upper().startswith("S") and raw_id[1:].isdigit():
                slide_num = int(raw_id[1:])
                auto_slide = slide_num + 1
            elif raw_id.isdigit():
                slide_num = int(raw_id)
                auto_slide = slide_num + 1
            else:
                slide_num = auto_slide
                auto_slide += 1
            entries.append({
                "id": raw_id or f"S{slide_num}",
                "slide": slide_num,
                "text": " ".join(m.group("quote").split()),
                "beat": " ".join((m.group("beat") or "").split()),
            })
        if not entries:
            continue
        title, budget = head.group(1), None
        if (tr := TRAILER.search(title)) and (amt := AMOUNT.search(tr.group(1))):
            budget = seconds_of(*amt.groups())
            title = title[: tr.start()].rstrip()
        found.append((title, budget, entries))
    return found


def fmt_mmss(sec: float) -> str:
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("storyboard", type=Path)
    parser.add_argument("--target", help="target speaking duration, e.g. 13.5m or 810s")
    parser.add_argument("--export-notes", type=Path, help="export per-slide speaker notes JSON")
    args = parser.parse_args()

    sections = parse_storyboard(args.storyboard.read_text())
    if not sections:
        raise SystemExit(
            "no narration found: parts are '### Heading (~90 s)' and lines are '- S2 \"Spoken text...\" [visual beat]'"
        )

    wps = float(setting("target", "words_per_second", 2.4, "TALK_WPS"))
    pause_s = float(setting("target", "slide_pause_s", 1.0, "TALK_PAUSE_S"))
    default_target_min = setting("target", "speaking_minutes", None)

    rows = []
    notes_by_slide: dict[str, dict] = {}
    over = False
    total_s = 0.0
    total_words = 0
    cursor_s = 0.0
    long_slides = []

    for part_title, budget, entries in sections:
        part_words = 0
        part_s = 0.0
        for e in entries:
            w = len(WORD.findall(e["text"]))
            sec = w / wps + pause_s
            start_s = cursor_s
            end_s = cursor_s + sec
            cursor_s = end_s
            part_words += w
            part_s += sec
            if sec > 80.0:
                long_slides.append((e["id"], sec))

            key = str(e["slide"])
            stamp = f"[{fmt_mmss(start_s)} - {fmt_mmss(end_s)} | {round(sec)}s]"
            beat_prefix = f"Visual beat: {e['beat']}\n" if e["beat"] else ""
            if key in notes_by_slide:
                notes_by_slide[key]["text"] += " " + e["text"]
                notes_by_slide[key]["seconds"] = round(notes_by_slide[key]["seconds"] + sec, 1)
                notes_by_slide[key]["words"] += w
                notes_by_slide[key]["end_s"] = round(end_s, 1)
                notes_by_slide[key]["formatted"] = (
                    f"[{fmt_mmss(notes_by_slide[key]['start_s'])} - {fmt_mmss(end_s)} | "
                    f"{round(notes_by_slide[key]['seconds'])}s] {notes_by_slide[key]['text']}"
                )
            else:
                notes_by_slide[key] = {
                    "slide": e["slide"],
                    "part": part_title,
                    "beat": e["beat"],
                    "words": w,
                    "start_s": round(start_s, 1),
                    "end_s": round(end_s, 1),
                    "seconds": round(sec, 1),
                    "text": e["text"],
                    "formatted": f"{stamp} {beat_prefix}{e['text']}",
                }

        total_s += part_s
        total_words += part_words
        flag = ""
        if budget is not None and part_s > budget * 1.10:
            flag = f"  OVER by {part_s - budget:.0f}s"
            over = True
        rows.append((part_title[:52], len(entries), part_words, part_s, budget, flag))

    width = max(len(r[0]) for r in rows)
    print(f"{'part':<{width}}  beats  words  speech   budget")
    for title, n, words, sec, budget, flag in rows:
        b_str = f"{budget:6.0f} s" if budget is not None else "      -"
        print(f"{title:<{width}}  {n:5d}  {words:5d}  {sec:5.0f} s  {b_str}{flag}")

    target_s = None
    if args.target:
        target_s = parse_target(args.target)
    elif default_target_min is not None:
        target_s = float(default_target_min) * 60.0

    summary = f"total: {total_words} words across {len(notes_by_slide)} slides, {fmt_mmss(total_s)} spoken (@ {wps:.1f} w/s)"
    if target_s:
        summary += f"; target {fmt_mmss(target_s)}"
        if total_s > target_s * 1.10:
            summary += f" -> OVER by {total_s - target_s:.0f}s (cut words in storyboard before building!)"
            over = True
        elif total_s < target_s * 0.78:
            summary += f" -> under target by {target_s - total_s:.0f}s"
    print(summary)

    for sid, sec in long_slides:
        print(f"note: {sid} speaks for {sec:.0f}s (>80s) — consider splitting into two progressive beats")

    notes_out = args.export_notes or (OUT / "storyboard_notes.json")
    notes_out.parent.mkdir(parents=True, exist_ok=True)
    notes_out.write_text(json.dumps(notes_by_slide, indent=2) + "\n")
    print(f"exported speaker notes -> {shown(notes_out)}")

    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
