"""Check spatial and actor continuity across consecutive slide joins.

Slide counterpart to `explainer-video/scripts/check_joins.py`:
- Reports shared geometric anchors (shapes at identical `(x, y, w, h)` coordinates across
  consecutive slides, such as progressive build stages or bookend maps) and shared domain terms.
- Flags consecutive mechanism slides that share neither spatial anchors nor actor terms (potential
  jarring full-screen wipe inside a progressive explanation).

Usage:
    talk joins Talk_15min.pptx
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from pptx import Presentation

from talk_project import ROOT, setting

EMU = 914400.0
WORD_RE = re.compile(r"[A-Za-z0-9]+")
STOP = {"the", "and", "for", "with", "while", "from", "into", "only", "that", "this", "more", "under", "every"}


def slide_signature(slide) -> tuple[set[tuple[float, float, float, float]], set[str]]:
    boxes: set[tuple[float, float, float, float]] = set()
    terms: set[str] = set()
    for sh in slide.shapes:
        x, y, w, h = (round(sh.left / EMU, 2), round(sh.top / EMU, 2), round(sh.width / EMU, 2), round(sh.height / EMU, 2))
        # Ignore top-left title band and bottom-right slide number placeholder
        if y > 0.95 and not (x > 8.5 and y > 4.9):
            boxes.add((x, y, w, h))
        if sh.has_text_frame:
            txt = sh.text_frame.text.strip()
            if not (txt.isdigit() and x > 8.5 and y > 4.9):
                for tok in WORD_RE.findall(txt.lower()):
                    if len(tok) >= 3 and tok not in STOP and not tok.isdigit():
                        terms.add(tok)
    return boxes, terms


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--main-slides", type=int, default=int(setting("target", "main_slides", 17)))
    args = parser.parse_args()

    deck = (ROOT / args.deck).resolve() if not args.deck.is_absolute() else args.deck.resolve()
    prs = Presentation(str(deck))

    sigs = [slide_signature(sl) for sl in list(prs.slides)[: args.main_slides]]
    joins = []
    for i in range(len(sigs) - 1):
        b1, t1 = sigs[i]
        b2, t2 = sigs[i + 1]
        same_boxes = len(b1 & b2)
        shared_terms = sorted(t1 & t2)[:6]
        kind = "progressive-anchor" if same_boxes >= 2 else ("shared-actors" if shared_terms else "section-cut")
        joins.append({
            "join": f"S{i+1:02d} -> S{i+2:02d}",
            "identical_boxes": same_boxes,
            "shared_terms": shared_terms,
            "kind": kind,
        })
        print(f"{joins[-1]['join']}  [{kind:<18}]  anchored_shapes={same_boxes:2d}  shared={', '.join(shared_terms[:4]) or '-'}")

    # Also check Bookend Map match (system map slide vs conclusion slide)
    if len(sigs) >= 6:
        concl_boxes, _ = sigs[-1]
        best_early = max(range(1, len(sigs) - 2), key=lambda k: len(sigs[k][0] & concl_boxes))
        bookend_shared = len(sigs[best_early][0] & concl_boxes)
        print(f"bookend   S{best_early+1:02d} <-> S{len(sigs):02d}  anchored_shapes={bookend_shared:2d}")


if __name__ == "__main__":
    main()
