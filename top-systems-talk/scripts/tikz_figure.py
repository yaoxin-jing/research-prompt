"""Compile a paper's TikZ figure (.tex) to SVG, PDF, optional 300-DPI PNG, and named-node JSON.

Ported from `explainer-video/scripts/tikz_figure.py` so slides and explainer videos can import or
annotate exact paper figures using their named TikZ anchors (`sw`, `ne`, `c`).

    talk figure paper/figures/overview.tex --png
    talk figure paper/figures/overview.tex --name step1 --before '\\def\\StepOne{}' --png
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from talk_project import OUT, ROOT, SETTINGS, shown

MARK = "#010203"
FIGURES = OUT / "figures"

WRAPPER = r"""\documentclass[letterpaper,twocolumn,10pt]{article}
@PREAMBLE@
\usepackage[active,tightpage]{preview}
\setlength\PreviewBorder{0pt}
\pagestyle{empty}
\makeatletter
\newwrite\nodesout
\newcount\evdepth
\newcount\evpicture
\directlua{evseen = {}}
\def\evexportnode#1{%
  \pgfpointanchor{#1}{south west}\pgf@xa=\pgf@x\pgf@ya=\pgf@y
  \pgfpointanchor{#1}{north east}\pgf@xb=\pgf@x\pgf@yb=\pgf@y
  \pgfpointanchor{#1}{center}%
  \immediate\write\nodesout{"\detokenize{#1}": [\the\evpicture, \strip@pt\pgf@xa, \strip@pt\pgf@ya, \strip@pt\pgf@xb, \strip@pt\pgf@yb, \strip@pt\pgf@x, \strip@pt\pgf@y],}}
\def\evexportall{%
  \pgfpointanchor{current bounding box}{south west}\pgf@xa=\pgf@x\pgf@ya=\pgf@y
  \pgfpointanchor{current bounding box}{north east}%
  \immediate\write\nodesout{"@bbox\the\evpicture": [\the\evpicture, \strip@pt\pgf@xa, \strip@pt\pgf@ya, \strip@pt\pgf@x, \strip@pt\pgf@y],}%
  \directlua{
    for _, name in ipairs(tex.hashtokens()) do
      local n = name:match("^pgf@sh@ns@(.+)$")
      if n and not evseen[n] and n \string~= "current bounding box" and n \string~= "current page"
         and not n:match("^current path bounding box") then
        evseen[n] = true
        tex.sprint("\string\\evexportnode{" .. n .. "}")
      end
    end
  }%
  \pgfmathtruncatemacro\evblue{3+\the\evpicture}%
  \draw[draw={rgb,255:red,1;green,2;blue,\evblue},line width=0pt]
    (current bounding box.south west) rectangle (current bounding box.north east);
  \global\advance\evpicture1 }
\tikzset{every picture/.append style={
  execute at begin picture={\global\advance\evdepth1 },
  execute at end picture={\ifnum\evdepth=1 \evexportall\fi\global\advance\evdepth-1 }}}
\AtBeginDocument{\immediate\openout\nodesout=nodes.jsonl}
\AtEndDocument{\immediate\closeout\nodesout}
\makeatother
\begin{document}
@BEFORE@
\begin{preview}\hbox{\ignorespaces\input{@FIGURE@}\unskip}\end{preview}
\end{document}
"""


def compile_figure(source: Path, name: str | None = None, before: str = "", make_png: bool = False) -> dict:
    source = (ROOT / source).resolve() if not Path(source).is_absolute() else Path(source)
    settings = SETTINGS.get("figures", {})
    preamble = settings.get("preamble", r"\usepackage{tikz}")
    texinputs = [str((ROOT / d).resolve()) for d in settings.get("texinputs", ["."])]
    name = name or source.stem
    svg, pdf_out, png_out, nodes = (
        FIGURES / f"{name}.svg",
        FIGURES / f"{name}.pdf",
        FIGURES / f"{name}.png",
        FIGURES / f"{name}.json",
    )
    key = hashlib.sha1(json.dumps([source.read_text(), preamble, before, WRAPPER]).encode()).hexdigest()
    if nodes.exists() and svg.exists() and (not make_png or png_out.exists()) and json.loads(nodes.read_text()).get("@key") == key:
        data = json.loads(nodes.read_text())
        return {"svg": shown(svg), "pdf": shown(pdf_out), "png": shown(png_out) if png_out.exists() else None,
                "nodes": shown(nodes), "named_nodes": len(data["nodes"])}

    tex_root = str((ROOT / settings.get("cwd", ".")).resolve())
    relative = os.path.relpath(source, tex_root)
    env = {**os.environ, "TEXINPUTS": os.pathsep.join([tex_root, *texinputs]) + os.pathsep}
    with tempfile.TemporaryDirectory() as tmp:
        doc = WRAPPER.replace("@PREAMBLE@", preamble).replace("@BEFORE@", before).replace("@FIGURE@", relative)
        (Path(tmp) / "figure.tex").write_text(doc)
        run = subprocess.run(["lualatex", "-interaction=nonstopmode", "figure.tex"],
                             cwd=tmp, env=env, capture_output=True, text=True)
        pdf = Path(tmp) / "figure.pdf"
        log = (Path(tmp) / "figure.log").read_text(errors="replace") if (Path(tmp) / "figure.log").exists() else run.stdout
        if not pdf.exists() or not (Path(tmp) / "nodes.jsonl").exists():
            raise SystemExit(f"[tikz_figure] {shown(source)} did not compile:\n{log[-2000:]}")
        lines = (Path(tmp) / "nodes.jsonl").read_text().strip().rstrip(",")
        raw = json.loads("{" + lines.replace("\n", "") + "}")
        FIGURES.mkdir(parents=True, exist_ok=True)
        subprocess.run(["pdftocairo", "-svg", str(pdf), str(Path(tmp) / "figure.svg")], check=True)
        pairs = [(Path(tmp) / "figure.svg", svg), (pdf, pdf_out)]
        if make_png:
            subprocess.run(["pdftocairo", "-png", "-r", "300", "-singlefile", str(pdf), str(Path(tmp) / "figure")], check=True)
            pairs.append((Path(tmp) / "figure.png", png_out))
        for made, kept in pairs:
            aside = kept.with_name(f".{os.getpid()}-{kept.name}")
            shutil.copyfile(made, aside)
            os.replace(aside, kept)

    boxes = {v[0]: v[1:] for n, v in raw.items() if n.startswith("@bbox")}

    def frac(k, x, y):
        x0, y0, x1, y1 = boxes[k]
        return [round((x - x0) / (x1 - x0), 5), round((y - y0) / (y1 - y0), 5)]

    table = {
        n: {"picture": v[0], "sw": frac(v[0], v[1], v[2]), "ne": frac(v[0], v[3], v[4]), "c": frac(v[0], v[5], v[6])}
        for n, v in raw.items() if not n.startswith("@bbox")
    }
    sizes = [[round(boxes[k][2] - boxes[k][0], 3), round(boxes[k][3] - boxes[k][1], 3)] for k in sorted(boxes)]
    aside = nodes.with_name(f".{os.getpid()}-{nodes.name}")
    aside.write_text(json.dumps({"@key": key, "@size_pt": sizes[0], "@pictures_pt": sizes, "nodes": table}) + "\n")
    os.replace(aside, nodes)
    return {"svg": shown(svg), "pdf": shown(pdf_out), "png": shown(png_out) if make_png else None,
            "nodes": shown(nodes), "named_nodes": len(table)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("--name")
    parser.add_argument("--before", default="")
    parser.add_argument("--png", action="store_true", help="also rasterize 300-DPI PNG for slide embedding")
    args = parser.parse_args()
    print(json.dumps(compile_figure(args.source, args.name, args.before, args.png)))


if __name__ == "__main__":
    main()
