"""Project root, semantic palette, and LaTeX colour resolution for top-systems-talk.

Adapted from explainer-video's `project.py` and `explainer_video.py` so a single project
folder (with `talk-project.toml` or `explainer-video.toml`) shares identical semantic colours,
neutral roles (`INK`, `TEXT`, `GREY`, `PALE`, `FAILURE`, `HIGHLIGHT`), and output paths across
PowerPoint decks and Manim explainer videos.

    talk palette                    # print resolved palette & roles JSON
    talk palette --export qa/palette.json
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path

CONFIG_NAMES = ("talk-project.toml", "explainer-video.toml")

BUILT_IN = {
    "ink": "#1E293B",
    "grey": "#64748B",
    "grayBar": "#94A3B8",
    "pale": "#F1F5F9",
    "border": "#CBD5E1",
    "failure": "#DC2626",
    "failureFill": "#FEE2E2",
    "blue": "#2563EB",
    "blueFill": "#DBEAFE",
    "blueSoft": "#EFF6FF",
    "navy": "#1F4E79",
    "orange": "#D97706",
    "orangeInk": "#B45309",
    "orangeFill": "#FEF3C7",
    "green": "#15803D",
    "greenFill": "#DCFCE7",
    "teal": "#0F766E",
    "tealFill": "#CCFBF1",
    "purple": "#7D5BA6",
    "red": "#DC2626",
    "yellow": "#E3B23C",
    "black": "#000000",
    "white": "#FFFFFF",
}

ROLE_DEFAULTS = {
    "ink": "ink",
    "text": "ink",
    "grey": "grey",
    "pale": "pale",
    "failure": "failure",
    "highlight": "orange",
}

PALETTE_DOC = r"""\documentclass{article}
\usepackage{xcolor}
\newwrite\palout
\def\report#1{\extractcolorspecs{#1}\palmodel\palspec
  \convertcolorspec{\palmodel}{\palspec}{HTML}\palhex
  \immediate\write\palout{#1\space\palhex}}
\def\reportall#1{\immediate\openout\palout=#1
  \directlua{
    for _, name in ipairs(tex.hashtokens()) do
      local c = name:match("^\string\\color@(.+)$")
      if c and c:match("^[\csstring\%w]+$") then tex.sprint("\string\\report{" .. c .. "}") end
    end
  }\immediate\closeout\palout}
\reportall{base.tsv}
@PREAMBLE@
\begin{document}
\reportall{palette.tsv}
\end{document}
"""


def find_root(start: Path | None = None) -> tuple[Path, Path | None]:
    if env := os.environ.get("TALK_PROJECT_ROOT") or os.environ.get("EXPLAINER_VIDEO_ROOT"):
        root = Path(env).resolve()
        for name in CONFIG_NAMES:
            if (root / name).is_file():
                return root, root / name
        return root, None
    here = (start or Path.cwd()).resolve()
    if here.is_file():
        here = here.parent
    for folder in (here, *here.parents):
        for name in CONFIG_NAMES:
            if (folder / name).is_file():
                return folder, folder / name
    return here, None


ROOT, CONFIG_PATH = find_root()
SETTINGS: dict = tomllib.loads(CONFIG_PATH.read_text()) if CONFIG_PATH else {}
OUT = ROOT / os.environ.get("TALK_PROJECT_OUT", SETTINGS.get("out", "qa"))


def setting(section: str, key: str, default, env: str | None = None):
    if env and env in os.environ:
        val = os.environ[env]
        if isinstance(default, bool):
            return val.lower() not in ("0", "false", "no", "")
        return type(default)(val) if default is not None else val
    return SETTINGS.get(section, {}).get(key, default)


def shown(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def latex_palette(preamble: str, texinputs: list[str]) -> dict[str, str]:
    cache = OUT / "latex_palette.json"
    key = hashlib.sha1(json.dumps([preamble, texinputs]).encode()).hexdigest()
    if cache.exists():
        data = json.loads(cache.read_text())
        if data.get("key") == key and all(Path(f).exists() and Path(f).stat().st_mtime == m for f, m in data["inputs"].items()):
            return data["colours"]
    folders = [str((ROOT / d).resolve()) for d in (texinputs or ["."])]
    env = {**os.environ, "TEXINPUTS": os.pathsep.join(folders) + os.pathsep}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "palette.tex").write_text(PALETTE_DOC.replace("@PREAMBLE@", preamble))
        run = subprocess.run(["lualatex", "-recorder", "-interaction=nonstopmode", "palette.tex"],
                             cwd=tmp, env=env, capture_output=True, text=True)
        table = Path(tmp) / "palette.tsv"
        if not table.exists() or not table.read_text().strip():
            raise SystemExit(f"[talk_palette] LuaLaTeX could not load palette preamble:\n{run.stdout[-1200:]}")

        def read_tsv(p: Path) -> dict[str, str]:
            return {n: "#" + code.upper() for n, code in (ln.split() for ln in p.read_text().splitlines() if ln.strip())}

        base = read_tsv(Path(tmp) / "base.tsv")
        colours = {n: c for n, c in read_tsv(table).items() if base.get(n) != c}
        inputs = {}
        for line in (Path(tmp) / "palette.fls").read_text().splitlines():
            if line.startswith("INPUT "):
                p = (Path(tmp) / line[6:]).resolve()
                if p.is_relative_to(ROOT):
                    inputs[str(p)] = p.stat().st_mtime
    OUT.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"key": key, "inputs": inputs, "colours": colours}, indent=2) + "\n")
    return colours


def resolve_palette() -> dict[str, str]:
    colours = {k: v.upper() for k, v in BUILT_IN.items()}
    if preamble := SETTINGS.get("palette", {}).get("preamble"):
        colours.update(latex_palette(preamble, SETTINGS["palette"].get("texinputs", [])))
    for k, v in SETTINGS.get("colours", {}).items():
        colours[k] = v.upper() if v.startswith("#") else f"#{v.upper()}"
    return colours


def colour(name: str, pal: dict[str, str] | None = None) -> str:
    if re.fullmatch(r"#?[0-9A-Fa-f]{6}", name):
        return ("#" + name.lstrip("#")).upper()
    pal = pal or resolve_palette()
    if name not in pal:
        near = difflib.get_close_matches(name, pal, n=5)
        raise KeyError(f"no colour {name!r} in palette; close matches: {near}")
    return pal[name]


def resolve_roles(pal: dict[str, str] | None = None) -> dict[str, str]:
    pal = pal or resolve_palette()
    cfg_roles = SETTINGS.get("roles", {})
    return {r: colour(cfg_roles.get(r, default), pal) for r, default in ROLE_DEFAULTS.items()}


def export_bundle() -> dict:
    pal = resolve_palette()
    roles = resolve_roles(pal)
    # pptxgenjs expects 6-char hex without '#', while CSS/Manim expects '#RRGGBB'
    pptx_hex = {k: v.lstrip("#") for k, v in pal.items()}
    pptx_roles = {k: v.lstrip("#") for k, v in roles.items()}
    return {
        "root": str(ROOT),
        "config": str(CONFIG_PATH) if CONFIG_PATH else None,
        "colours": pal,
        "roles": roles,
        "pptx": {"colours": pptx_hex, "roles": pptx_roles},
        "type": {
            "font": setting("type", "font", "Arial"),
            "min_size": setting("type", "min_size", 12),
            "background": setting("type", "background", "#FFFFFF").lstrip("#"),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cmd", nargs="?", default="palette", choices=("palette", "out", "root"))
    parser.add_argument("--export", type=Path, help="write resolved palette bundle to JSON path")
    args = parser.parse_args()

    if args.cmd == "out":
        print(OUT)
        return
    if args.cmd == "root":
        print(ROOT)
        return

    bundle = export_bundle()
    target = args.export or (OUT / "palette.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(bundle, indent=2) + "\n")
    print(json.dumps({"saved": shown(target), "roles": bundle["roles"], "count": len(bundle["colours"])}))


if __name__ == "__main__":
    main()
