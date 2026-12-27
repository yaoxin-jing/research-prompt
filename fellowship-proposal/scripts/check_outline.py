#!/usr/bin/env python3
"""
Verify outline.md BEFORE drafting prose (mirrors check_storyboard.py in top-systems-talk).
Checks: compliance matrix, unifying thesis, locked canonical vocabulary, causal motivation
order, 1->2->3 non-dominoed pillars, explicit page budget, and Simplifications log.
"""

import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    ("Compliance Matrix", r"^##\s+.*compliance", "Add `## Compliance Matrix` with live sponsor limits & URL."),
    ("Unifying Thesis", r"^##\s+.*(?:thesis|vision)", "Add `## Unifying Thesis` (1 repeatable sentence)."),
    ("Canonical Vocabulary", r"^##\s+.*(?:vocab|canonical|terminolog)", "Add `## Canonical Vocabulary` locking actors, assets, and 1->2->3 pillars."),
    ("Causal Motivation", r"^##\s+.*(?:motivation|running example|causal)", "Add `## Causal Motivation` (Running Example -> Entities/Threats -> Challenges -> Tradeoff)."),
    ("Thrusts / Aims Plan", r"^##\s+.*(?:aims|thrusts|plan)", "Add `## Aims / Thrusts` in exact 1 -> 2 -> 3 order with fallbacks."),
    ("Page Budget", r"^##\s+.*page\s*budget", "Add `## Page Budget` allocating fractions of pages across sections."),
    ("Simplifications Log", r"^##\s+.*simplification", "Add `## Simplifications` recording any deliberate abstractions relative to primary sources."),
]


def main():
    ap = argparse.ArgumentParser(description="Validate a fellowship proposal outline.md before drafting LaTeX.")
    ap.add_argument("outline", help="Path to outline.md")
    ap.add_argument("--max-pages", type=float, help="Target body/total page limit to check budget sum against")
    args = ap.parse_args()

    path = Path(args.outline)
    if not path.exists():
        print(f"ERROR: Outline not found: {path}", file=sys.stderr)
        sys.exit(2)

    text = path.read_text(encoding="utf-8", errors="ignore")
    errors = []
    warnings = []

    print(f"=== Outline Check: {path.name} ===")

    for label, pat, hint in REQUIRED_SECTIONS:
        if not re.search(pat, text, re.I | re.M):
            errors.append(f"Missing `{label}` section. {hint}")

    # Check that at least 2 numbered aims/thrusts are present
    aims = re.findall(r"(?:^|\n)\s*(?:###|-|\*)\s*(?:Aim|Thrust|Objective)\s*([1-4])\b", text, re.I)
    if len(set(aims)) < 2:
        warnings.append("Fewer than 2 numbered Aims/Thrusts detected (`Aim 1`, `Aim 2`, ...).")
    else:
        ordered = [int(a) for a in aims]
        if ordered != sorted(ordered):
            warnings.append(f"Aim/Thrust numbering appears out of order: {ordered} (enforce exact 1 -> 2 -> 3 mirroring).")

    # Check fallback/pitfall presence
    if not re.search(r"\b(?:fallback|pitfall|alternative|de-risk)\b", text, re.I):
        warnings.append("No fallback/pitfall plan noted; ensure aims are non-dominoed.")

    # Check page budget sum if page fractions like (0.35p) or 0.50p are written
    budget_sec = re.search(r"^##\s+[^\n]*page\s*budget[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.I | re.M | re.S)
    if budget_sec:
        nums = [float(x) for x in re.findall(r"\b(\d+(?:\.\d+)?)\s*(?:p|pp|page|pages)\b", budget_sec.group(1), re.I)]
        if nums:
            total = round(sum(nums), 2)
            print(f"Detected page-budget sum: {total:.2f} pages ({nums})")
            if args.max_pages and total > args.max_pages + 0.05:
                errors.append(f"Page budget sums to {total:.2f}p, exceeding --max-pages {args.max_pages:.2f}p.")
            elif args.max_pages and total < args.max_pages - 0.35:
                warnings.append(f"Page budget sums to {total:.2f}p, noticeably under --max-pages {args.max_pages:.2f}p.")

    if errors:
        print(f"HARD ERRORS ({len(errors)}):")
        for e in errors:
            print(f"  [ERROR] {e}")
    else:
        print("HARD ERRORS: 0")

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN]  {w}")
    else:
        print("WARNINGS: 0")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
