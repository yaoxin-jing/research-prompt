"""Snapshot the current deck, storyboard, and scripts into `<out>/versions/v<N>/` before edits.

Implements Section 6 ("Feedback rounds -> 1. Keep the previous version") from `explainer-video`:
never overwrite a working draft without archiving `v<N>/` so the user can compare or revert.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from talk_project import OUT, ROOT, SETTINGS, shown


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", default="", help="optional short note for this snapshot")
    args = parser.parse_args()

    versions_dir = OUT / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(
        int(p.name[1:]) for p in versions_dir.iterdir()
        if p.is_dir() and p.name.startswith("v") and p.name[1:].isdigit()
    )
    next_n = (existing[-1] + 1) if existing else 1
    dest = versions_dir / f"v{next_n}"
    dest.mkdir(parents=True, exist_ok=True)

    copied = []
    candidates = [
        ROOT / SETTINGS.get("deck", "Talk_15min.pptx"),
        *ROOT.glob("*.pptx"),
        ROOT / "storyboard.md",
        ROOT / "outline.md",
        ROOT / "talk-project.toml",
    ]
    seen = set()
    for p in candidates:
        if p.exists() and p.is_file() and p.resolve() not in seen:
            seen.add(p.resolve())
            shutil.copy2(p, dest / p.name)
            copied.append(p.name)

    scripts_dir = ROOT / "scripts"
    if scripts_dir.is_dir():
        dest_scripts = dest / "scripts"
        dest_scripts.mkdir(exist_ok=True)
        for sp in scripts_dir.glob("*.js"):
            shutil.copy2(sp, dest_scripts / sp.name)
            copied.append(f"scripts/{sp.name}")
        for sp in scripts_dir.glob("*.py"):
            shutil.copy2(sp, dest_scripts / sp.name)
            copied.append(f"scripts/{sp.name}")

    meta = {"version": f"v{next_n}", "label": args.label, "files": copied}
    (dest / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({"archived": shown(dest), "files": copied}))


if __name__ == "__main__":
    main()
