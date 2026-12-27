"""Verify that a slide storyboard satisfies Sections 1 & 2 before any slide code is written.

Checks:
1. `1. Get the content right first`:
   - `talk-project.toml` `[project] sources` and `running_example` declared
   - Explicit `## Simplifications` section present in `storyboard.md`
   - No leaked manuscript `TODO` / `FIXME` / `TBD` markers
2. `2. Storyboard before code`:
   - All Four Decisions present (`Visual thesis`, `Audience`, `Misconception` / `question`, `aha`)
   - Budgeted part headings (`### Part (~120 s)`)
   - Every slide beat `- S<N> "Spoken script..." [visual beat]` has BOTH spoken narration and a
     non-empty `[visual beat]` bracket description, in sequential order `S1..SN`.

Usage:
    talk check-storyboard storyboard.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from talk_project import CONFIG_PATH, SETTINGS
from talk_speech import parse_storyboard

LEAK_RE = re.compile(r"\b(TODO|FIXME|XXX|TBD)\b")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("storyboard", type=Path)
    args = parser.parse_args()

    text = args.storyboard.read_text()
    low = text.lower()

    errors: list[str] = []
    warnings: list[str] = []

    # Section 0 & 1 checks: project config + sources + simplifications + no draft TODO leaks
    if not CONFIG_PATH:
        warnings.append("No talk-project.toml found at project root (recommended by Section 0).")
    else:
        proj = SETTINGS.get("project", {})
        if not proj.get("sources"):
            errors.append("talk-project.toml [project] is missing `sources = [...]` (Section 1: sources of truth).")
        if not (proj.get("running_example") or proj.get("notes")):
            warnings.append("talk-project.toml [project] has no `running_example` noted.")

    if "simplification" not in low:
        errors.append(
            "storyboard.md is missing a `## Simplifications` section recording visual simplifications relative to sources (Section 1)."
        )

    for m in LEAK_RE.finditer(text):
        line_no = text[: m.start()].count("\n") + 1
        errors.append(f"storyboard.md line {line_no}: draft marker '{m.group(1)}' found — strip draft TODOs (Section 1).")

    # Section 2 checks: Four Decisions
    decision_checks = [
        ("visual thesis", "Visual thesis"),
        ("audience", "Audience"),
        ("misconception", "Misconception / naive question"),
        ("aha", "The 'aha' moment"),
    ]
    for needle, label in decision_checks:
        if needle not in low:
            errors.append(f"storyboard.md is missing Decision: '{label}' (Section 2: The four decisions).")

    sections = parse_storyboard(text)
    if not sections:
        errors.append("No budgeted sections with `- S<N> \"...\" [visual beat]` lines found.")
    else:
        slides_seen: list[int] = []
        for title, budget, entries in sections:
            if budget is None:
                warnings.append(f"Part '{title}' has no `(N s)` time budget in its heading.")
            for e in entries:
                slides_seen.append(e["slide"])
                if not e["beat"]:
                    errors.append(f"Slide S{e['slide']} is missing its `[visual beat]` bracket specification.")
                if len(e["text"].split()) < 4:
                    warnings.append(f"Slide S{e['slide']} has very short spoken narration (<4 words).")

        expected = list(range(1, len(slides_seen) + 1))
        if sorted(set(slides_seen)) != list(range(1, max(slides_seen) + 1)):
            warnings.append(f"Slide numbering has gaps: {slides_seen} (expected contiguous 1..{max(slides_seen)}).")

    result = {
        "storyboard": str(args.storyboard),
        "parts": len(sections),
        "slides": sum(len(e) for _, _, e in sections),
        "errors": len(errors),
        "warnings": len(warnings),
    }
    print(json.dumps(result, indent=2))
    for err in errors:
        print(f"ERROR: {err}")
    for warn in warnings:
        print(f"WARN:  {warn}")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
