"""Extract 450-DPI lossless vector crops and progressive spotlight overlays from a paper PDF.

When only a compiled `.pdf` paper is available (no `.tex` TikZ sources), never redraw the
author's clean vector figures as chunky PowerPoint block-arrow shapes. Instead, crop the
vector regions directly at 450 DPI via PyMuPDF and optionally generate dimmed-context
progressive spotlight variants (`veil_alpha = 196`) for step-by-step walkthrough slides.

Usage:
    talk pdf-crop paper.pdf 5 51,66,297,252 assets/figs/fig1.png
    talk pdf-crop paper.pdf --list-captions
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops


def trim_white(im: Image.Image, pad: int = 16) -> Image.Image:
    bg = Image.new("RGB", im.size, (255, 255, 255))
    bbox = ImageChops.difference(im, bg).getbbox()
    if not bbox:
        return im
    return im.crop((
        max(0, bbox[0] - pad),
        max(0, bbox[1] - pad),
        min(im.width, bbox[2] + pad),
        min(im.height, bbox[3] + pad),
    ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("page", nargs="?", type=int, help="1-based page number")
    parser.add_argument("rect", nargs="?", help="x0,y0,x1,y1 in PDF points")
    parser.add_argument("out", nargs="?", type=Path, help="output PNG path")
    parser.add_argument("--dpi", type=int, default=450)
    parser.add_argument("--list-captions", action="store_true", help="list all Figure/Table/Listing blocks & bboxes")
    args = parser.parse_args()

    doc = pymupdf.open(args.pdf)
    if args.list_captions or args.page is None:
        found = []
        for idx, page in enumerate(doc, start=1):
            for b in page.get_text("blocks"):
                txt = " ".join(b[4].split())
                if any(txt.startswith(k) for k in ("Figure ", "Fig.", "Table ", "Listing ")):
                    found.append({"page": idx, "bbox": [round(v, 1) for v in b[:4]], "caption": txt[:100]})
        print(json.dumps({"pages": len(doc), "captions": found}, indent=2))
        return

    coords = [float(v) for v in args.rect.split(",")]
    pix = doc[args.page - 1].get_pixmap(dpi=args.dpi, clip=pymupdf.Rect(*coords), alpha=False)
    im = trim_white(Image.frombytes("RGB", [pix.width, pix.height], pix.samples), pad=16)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.out)
    print(json.dumps({"saved": str(args.out), "width": im.width, "height": im.height, "aspect": round(im.width / im.height, 2)}))


if __name__ == "__main__":
    main()
