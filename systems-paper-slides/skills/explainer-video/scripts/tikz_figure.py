"""Compile one of the project's TikZ figures to SVG, with the positions of its named nodes.

    video figure paper/figures/timeline.tex            # writes <out>/figures/timeline.svg and .json
    video figure paper/figures/timeline.tex --name timeline-scaffold --before '\\def\\ScaffoldOnly{}'

The figure is typeset alone with the project's preamble (``[figures] preamble`` and
``texinputs`` in explainer-video.toml), cropped to its bounding box, and converted to SVG with
pdftocairo, so it looks exactly as it does in the document. While typesetting, every named node's
centre and box (its south-west and north-east anchors) is written out as fractions of the figure's
bounding box, x from the left and y from the bottom, and a marker rectangle of colour ``MARK`` is
drawn on the bounding box so that the importer can line the SVG up with those fractions.

``--before`` is LaTeX inserted just before the figure, to set a switch the figure reads (a
scaffold-only mode, a step counter for build-up layers, a label override).

Results are cached by the figure's source, the preamble and ``--before``: an unchanged figure is
not compiled again. Import them in a scene with ``explainer_video.TikzFigure``.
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

from project import OUT, ROOT, SETTINGS, shown

MARK = "#010203"  # picture 0's bounding-box marker colour; picture k uses blue 3 + k. No figure uses them.
FIGURES = OUT / "figures"

WRAPPER = r"""\documentclass[letterpaper,twocolumn,10pt]{article}
@PREAMBLE@
\usepackage[active,tightpage]{preview}
\setlength\PreviewBorder{0pt}
\pagestyle{empty}
\makeatletter
% Each top-level picture k writes its bounding box and the nodes first named in it (positions are
% only meaningful in the picture that drew them), then draws a marker rectangle on its bounding
% box in the colour rgb(1, 2, 3 + k).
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


def compile_figure(source: Path, name: str | None = None, before: str = "") -> tuple[Path, Path]:
    """The SVG and node JSON of ``source``, compiled if the cache is stale."""
    source = (ROOT / source).resolve() if not Path(source).is_absolute() else Path(source)
    settings = SETTINGS.get("figures", {})
    preamble = settings.get("preamble", r"\usepackage{tikz}")
    texinputs = [str((ROOT / d).resolve()) for d in settings.get("texinputs", ["."])]
    name = name or source.stem
    svg, nodes = FIGURES / f"{name}.svg", FIGURES / f"{name}.json"
    key = hashlib.sha1(json.dumps([source.read_text(), preamble, before, WRAPPER]).encode()).hexdigest()
    if nodes.exists() and svg.exists() and json.loads(nodes.read_text()).get("@key") == key:
        return svg, nodes
    tex_root = str((ROOT / settings.get("cwd", ".")).resolve())
    relative = os.path.relpath(source, tex_root)
    env = {**os.environ, "TEXINPUTS": os.pathsep.join([tex_root, *texinputs]) + os.pathsep}
    with tempfile.TemporaryDirectory() as tmp:
        doc = WRAPPER.replace("@PREAMBLE@", preamble).replace("@BEFORE@", before).replace("@FIGURE@", relative)
        (Path(tmp) / "figure.tex").write_text(doc)
        # LuaLaTeX, for the node listing. Errors are not fatal: pdfTeX-only features of the
        # document's packages (microtype's spacing) switch themselves off with an error.
        run = subprocess.run(["lualatex", "-interaction=nonstopmode", "figure.tex"],
                             cwd=tmp, env=env, capture_output=True, text=True)
        pdf = Path(tmp) / "figure.pdf"
        log = (Path(tmp) / "figure.log").read_text(errors="replace") if (Path(tmp) / "figure.log").exists() else run.stdout
        if not pdf.exists() or not (Path(tmp) / "nodes.jsonl").exists():
            raise SystemExit(f"[tikz_figure] {shown(source)} did not compile:\n{log[-2500:]}")
        errors = [line for line in log.splitlines() if line.startswith("! ") and "microtype" not in line]
        if errors:
            print(f"[tikz_figure] {shown(source)}: LaTeX reported {errors[:3]}; check the SVG")
        lines = (Path(tmp) / "nodes.jsonl").read_text().strip().rstrip(",")
        raw = json.loads("{" + lines.replace("\n", "") + "}")
        FIGURES.mkdir(parents=True, exist_ok=True)
        # Written aside and renamed, so a parallel render never reads a half-written file.
        subprocess.run(["pdftocairo", "-svg", str(pdf), str(Path(tmp) / "figure.svg")], check=True)
        for made, kept in ((Path(tmp) / "figure.svg", svg), (pdf, svg.with_suffix(".pdf"))):
            aside = kept.with_name(f".{os.getpid()}-{kept.name}")
            shutil.copyfile(made, aside)
            os.replace(aside, kept)
    boxes = {v[0]: v[1:] for n, v in raw.items() if n.startswith("@bbox")}

    def frac(k, x, y):
        x0, y0, x1, y1 = boxes[k]
        return [round((x - x0) / (x1 - x0), 5), round((y - y0) / (y1 - y0), 5)]

    table = {n: {"picture": v[0], "sw": frac(v[0], v[1], v[2]), "ne": frac(v[0], v[3], v[4]), "c": frac(v[0], v[5], v[6])}
             for n, v in raw.items() if not n.startswith("@bbox")}
    sizes = [[round(boxes[k][2] - boxes[k][0], 3), round(boxes[k][3] - boxes[k][1], 3)] for k in sorted(boxes)]
    aside = nodes.with_name(f".{os.getpid()}-{nodes.name}")
    aside.write_text(json.dumps({"@key": key, "@size_pt": sizes[0], "@pictures_pt": sizes, "nodes": table}, indent=0) + "\n")
    os.replace(aside, nodes)
    return svg, nodes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="the figure's .tex file (what the document \\inputs)")
    parser.add_argument("--name", help="output name; default: the file's stem")
    parser.add_argument("--before", default="", help="LaTeX inserted before the figure")
    args = parser.parse_args()
    svg, nodes = compile_figure(args.source, args.name, args.before)
    data = json.loads(nodes.read_text())
    print(json.dumps({"svg": shown(svg), "nodes": shown(nodes), "pictures_pt": data["@pictures_pt"], "named_nodes": len(data["nodes"])}))


if __name__ == "__main__":
    main()
