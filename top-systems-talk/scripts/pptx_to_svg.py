#!/usr/bin/env python3
"""Lightweight, self-contained pure-Python PPTX -> SVG converter.

Renders native PowerPoint (.pptx) slides (shapes, rounded rects, ovals, lines,
arrows, dashed borders, rich multi-run text boxes with wrapping & alignment,
tables, embedded images, and native bar/column/line charts) into crisp
960x540 (or proportional 16:9 / 4:3) vector SVGs — with zero LibreOffice or
PowerPoint dependency.

CLI matches the standard convention:
    pptx_to_svg.py DECK.pptx -o OUT_DIR
which writes `<OUT_DIR>/svg/slide_01.svg`, `slide_02.svg`, ...
"""

from __future__ import annotations

import argparse
import base64
import math
import zipfile
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

EMU_PER_PX = 9525.0  # 96 DPI (914400 EMU/in / 96 px/in)
EMU_PER_PT = 12700.0

DEFAULT_THEME = {
    "dk1": "000000", "lt1": "FFFFFF", "dk2": "222222", "lt2": "F6F6F6",
    "tx1": "000000", "bg1": "FFFFFF", "tx2": "222222", "bg2": "F6F6F6",
    "accent1": "0B77C5", "accent2": "1CA01C", "accent3": "E52521",
    "accent4": "F2A460", "accent5": "007FFF", "accent6": "555555",
    "hlink": "0B77C5", "folHlink": "555555",
}

DASH_MAP = {
    "solid": None,
    "dot": "2,3",
    "sysDot": "2,3",
    "dash": "7,4",
    "sysDash": "6,3",
    "lgDash": "12,4",
    "dashDot": "7,3,2,3",
    "lgDashDot": "12,3,2,3",
    "sysDashDot": "6,3,2,3",
}


def _hex_luminance(hx: str, lum_mod: float | None = None, lum_off: float | None = None,
                   tint: float | None = None, shade: float | None = None) -> str:
    hx = hx.lstrip("#")
    if len(hx) != 6:
        return hx
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    if tint is not None:
        r = r * tint + (1.0 - tint)
        g = g * tint + (1.0 - tint)
        b = b * tint + (1.0 - tint)
    if shade is not None:
        r *= shade
        g *= shade
        b *= shade
    if lum_mod is not None or lum_off is not None:
        lm = lum_mod if lum_mod is not None else 1.0
        lo = lum_off if lum_off is not None else 0.0
        r = min(1.0, max(0.0, r * lm + lo))
        g = min(1.0, max(0.0, g * lm + lo))
        b = min(1.0, max(0.0, b * lm + lo))
    return f"{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"


def _parse_color(parent: ET.Element | None, theme: dict[str, str]) -> tuple[str | None, float]:
    """Return ('#RRGGBB', opacity) from a fill/line element containing srgbClr or schemeClr."""
    if parent is None:
        return None, 1.0
    if parent.find("a:noFill", NS) is not None:
        return None, 0.0
    sf = parent.find("a:solidFill", NS)
    node = sf if sf is not None else parent
    c_el = node.find("a:srgbClr", NS)
    base_hex = None
    if c_el is not None:
        base_hex = c_el.get("val", "000000")
    else:
        c_el = node.find("a:schemeClr", NS)
        if c_el is not None:
            key = c_el.get("val", "dk1")
            base_hex = theme.get(key, DEFAULT_THEME.get(key, "000000"))
    if base_hex is None:
        return None, 1.0

    opacity = 1.0
    alpha_el = c_el.find("a:alpha", NS)
    if alpha_el is not None and alpha_el.get("val"):
        opacity = int(alpha_el.get("val")) / 100000.0
    lum_mod = int(c_el.find("a:lumMod", NS).get("val")) / 100000.0 if c_el.find("a:lumMod", NS) is not None else None
    lum_off = int(c_el.find("a:lumOff", NS).get("val")) / 100000.0 if c_el.find("a:lumOff", NS) is not None else None
    tint = int(c_el.find("a:tint", NS).get("val")) / 100000.0 if c_el.find("a:tint", NS) is not None else None
    shade = int(c_el.find("a:shade", NS).get("val")) / 100000.0 if c_el.find("a:shade", NS) is not None else None
    if any(v is not None for v in (lum_mod, lum_off, tint, shade)):
        base_hex = _hex_luminance(base_hex, lum_mod, lum_off, tint, shade)
    return f"#{base_hex}", opacity


def _load_theme(zf: zipfile.ZipFile) -> tuple[dict[str, str], str]:
    theme = dict(DEFAULT_THEME)
    body_font = "Arial"
    theme_files = [n for n in zf.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")]
    if not theme_files:
        return theme, body_font
    root = ET.fromstring(zf.read(sorted(theme_files)[0]))
    clr_scheme = root.find(".//a:clrScheme", NS)
    if clr_scheme is not None:
        for child in clr_scheme:
            tag = child.tag.split("}")[-1]
            srgb = child.find("a:srgbClr", NS)
            sysc = child.find("a:sysClr", NS)
            if srgb is not None and srgb.get("val"):
                theme[tag] = srgb.get("val")
            elif sysc is not None and sysc.get("lastClr"):
                theme[tag] = sysc.get("lastClr")
        theme["tx1"] = theme.get("dk1", "000000")
        theme["bg1"] = theme.get("lt1", "FFFFFF")
        theme["tx2"] = theme.get("dk2", "222222")
        theme["bg2"] = theme.get("lt2", "F6F6F6")
    minor = root.find(".//a:minorFont/a:latin", NS)
    if minor is not None and minor.get("typeface"):
        body_font = minor.get("typeface")
    return theme, body_font


def _load_rels(zf: zipfile.ZipFile, part_path: str) -> dict[str, str]:
    p = Path(part_path)
    rels_path = str(p.parent / "_rels" / f"{p.name}.rels").replace("\\", "/")
    if rels_path not in zf.namelist():
        return {}
    root = ET.fromstring(zf.read(rels_path))
    out: dict[str, str] = {}
    for rel in root.findall("rel:Relationship", NS):
        rid = rel.get("Id")
        tgt = rel.get("Target")
        if rid and tgt:
            if tgt.startswith("/"):
                resolved = tgt.lstrip("/")
            else:
                parts = list((p.parent / tgt).parts)
                clean: list[str] = []
                for seg in parts:
                    if seg == "..":
                        if clean:
                            clean.pop()
                    elif seg != ".":
                        clean.append(seg)
                resolved = "/".join(clean)
            out[rid] = resolved
    return out


def _char_width_factor(ch: str) -> float:
    if ch in "ilI|!.,;:'` ":
        return 0.30
    if ch in "fjrt()[]{}-/":
        return 0.38
    if ch in "mwMW@%":
        return 0.86
    if ch.isupper():
        return 0.66
    if ord(ch) > 0x2E80:  # CJK / wide symbols
        return 0.96
    return 0.54


def _measure_text_px(text: str, font_px: float, bold: bool = False) -> float:
    scale = 1.06 if bold else 1.0
    return sum(_char_width_factor(c) for c in text) * font_px * scale


def _wrap_runs(runs: list[dict], max_w: float) -> list[list[dict]]:
    """Wrap styled text runs into lines fitting max_w px."""
    if max_w <= 4:
        return [runs]
    lines: list[list[dict]] = []
    cur_line: list[dict] = []
    cur_w = 0.0

    # Tokenize runs into words/spaces while preserving style (also split literal '\n')
    tokens: list[dict] = []
    for run in runs:
        raw_txt = run["text"]
        for seg_i, txt in enumerate(raw_txt.split("\n")):
            if seg_i > 0:
                tokens.append({**run, "text": "\n", "br": True})
            i = 0
            while i < len(txt):
                if txt[i] == " ":
                    j = i
                    while j < len(txt) and txt[j] == " ":
                        j += 1
                    tokens.append({**run, "text": txt[i:j], "br": False})
                    i = j
                else:
                    j = i
                    while j < len(txt) and txt[j] != " ":
                        j += 1
                    tokens.append({**run, "text": txt[i:j], "br": False})
                    i = j

    for tok in tokens:
        if tok["br"]:
            lines.append(cur_line)
            cur_line = []
            cur_w = 0.0
            continue
        tw = _measure_text_px(tok["text"], tok["font_px"], tok["bold"])
        if cur_line and cur_w + tw > max_w + 1.5 and tok["text"].strip():
            # Strip trailing space on current line
            if cur_line and not cur_line[-1]["text"].strip():
                cur_line.pop()
            lines.append(cur_line)
            cur_line = [tok]
            cur_w = tw
        else:
            if not cur_line and not tok["text"].strip():
                continue
            cur_line.append(tok)
            cur_w += tw
    lines.append(cur_line)
    return lines


def _render_shape_geom(prst: str, x: float, y: float, w: float, h: float,
                       av_map: dict[str, int], fill_attr: str, stroke_attr: str,
                       marker_attrs: str = "", flip_h: bool = False, flip_v: bool = False) -> str:
    if prst == "line":
        x1, y1, x2, y2 = x, y, x + w, y + h
        if flip_h:
            x1, x2 = x2, x1
        if flip_v:
            y1, y2 = y2, y1
        return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" fill="none" {stroke_attr}{marker_attrs}/>'

    if prst == "rect":
        return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" {fill_attr} {stroke_attr}/>'

    if prst == "roundRect":
        adj = av_map.get("adj", 16667) / 100000.0
        r = min(w, h) * min(0.5, max(0.0, adj))
        return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" ry="{r:.2f}" {fill_attr} {stroke_attr}/>'

    if prst == "round2SameRect":
        adj1 = av_map.get("adj1", 16667) / 100000.0
        adj2 = av_map.get("adj2", 0) / 100000.0
        r1 = min(w, h) * min(0.5, max(0.0, adj1))
        r2 = min(w, h) * min(0.5, max(0.0, adj2))
        d = (
            f"M {x + r1:.2f},{y:.2f} L {x + w - r1:.2f},{y:.2f} "
            f"A {r1:.2f},{r1:.2f} 0 0 1 {x + w:.2f},{y + r1:.2f} "
            f"L {x + w:.2f},{y + h - r2:.2f} "
            f"A {r2:.2f},{r2:.2f} 0 0 1 {x + w - r2:.2f},{y + h:.2f} "
            f"L {x + r2:.2f},{y + h:.2f} "
            f"A {r2:.2f},{r2:.2f} 0 0 1 {x:.2f},{y + h - r2:.2f} "
            f"L {x:.2f},{y + r1:.2f} "
            f"A {r1:.2f},{r1:.2f} 0 0 1 {x + r1:.2f},{y:.2f} Z"
        )
        return f'<path d="{d}" {fill_attr} {stroke_attr}/>'

    if prst == "ellipse":
        return f'<ellipse cx="{x + w/2:.2f}" cy="{y + h/2:.2f}" rx="{w/2:.2f}" ry="{h/2:.2f}" {fill_attr} {stroke_attr}/>'

    if prst == "hexagon":
        dx = min(w * 0.25, h * 0.28)
        pts = [
            (x + dx, y), (x + w - dx, y), (x + w, y + h / 2),
            (x + w - dx, y + h), (x + dx, y + h), (x, y + h / 2),
        ]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "diamond":
        pts = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "triangle":
        pts = [(x + w / 2, y), (x + w, y + h), (x, y + h)]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "star4":
        cx, cy = x + w / 2, y + h / 2
        rx, ry = w / 2, h / 2
        irx, iry = rx * 0.24, ry * 0.24
        pts = [
            (cx, cy - ry), (cx + irx, cy - iry),
            (cx + rx, cy), (cx + irx, cy + iry),
            (cx, cy + ry), (cx - irx, cy + iry),
            (cx - rx, cy), (cx - irx, cy - iry),
        ]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "flowChartOffpageConnector":
        # Shield / downward pentagon
        sh_y = y + h * 0.72
        pts = [(x, y), (x + w, y), (x + w, sh_y), (x + w / 2, y + h), (x, sh_y)]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "cloud":
        # Clean scalable cloud silhouette inside (x, y, w, h)
        d = (
            f"M {x + 0.24*w:.2f},{y + 0.85*h:.2f} "
            f"C {x + 0.08*w:.2f},{y + 0.85*h:.2f} {x + 0.02*w:.2f},{y + 0.68*h:.2f} {x + 0.08*w:.2f},{y + 0.54*h:.2f} "
            f"C {x + 0.05*w:.2f},{y + 0.34*h:.2f} {x + 0.20*w:.2f},{y + 0.22*h:.2f} {x + 0.34*w:.2f},{y + 0.27*h:.2f} "
            f"C {x + 0.42*w:.2f},{y + 0.08*h:.2f} {x + 0.66*w:.2f},{y + 0.08*h:.2f} {x + 0.73*w:.2f},{y + 0.27*h:.2f} "
            f"C {x + 0.88*w:.2f},{y + 0.24*h:.2f} {x + 0.99*w:.2f},{y + 0.42*h:.2f} {x + 0.94*w:.2f},{y + 0.60*h:.2f} "
            f"C {x + 0.98*w:.2f},{y + 0.76*h:.2f} {x + 0.86*w:.2f},{y + 0.85*h:.2f} {x + 0.75*w:.2f},{y + 0.85*h:.2f} Z"
        )
        return f'<path d="{d}" {fill_attr} {stroke_attr}/>'

    if prst in ("rightArrow", "leftArrow", "downArrow", "upArrow"):
        head = min(w, h) * 0.42
        if prst == "rightArrow":
            pts = [(x, y + h*0.25), (x + w - head, y + h*0.25), (x + w - head, y),
                   (x + w, y + h*0.5), (x + w - head, y + h), (x + w - head, y + h*0.75), (x, y + h*0.75)]
        elif prst == "leftArrow":
            pts = [(x + w, y + h*0.25), (x + head, y + h*0.25), (x + head, y),
                   (x, y + h*0.5), (x + head, y + h), (x + head, y + h*0.75), (x + w, y + h*0.75)]
        elif prst == "downArrow":
            pts = [(x + w*0.25, y), (x + w*0.75, y), (x + w*0.75, y + h - head), (x + w, y + h - head),
                   (x + w*0.5, y + h), (x, y + h - head), (x + w*0.25, y + h - head)]
        else:
            pts = [(x + w*0.25, y + h), (x + w*0.75, y + h), (x + w*0.75, y + head), (x + w, y + head),
                   (x + w*0.5, y), (x, y + head), (x + w*0.25, y + head)]
        pstr = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        return f'<polygon points="{pstr}" {fill_attr} {stroke_attr}/>'

    if prst == "can":
        ry = min(h * 0.16, 12.0)
        d = (
            f"M {x:.2f},{y + ry:.2f} A {w/2:.2f},{ry:.2f} 0 0 1 {x + w:.2f},{y + ry:.2f} "
            f"L {x + w:.2f},{y + h - ry:.2f} A {w/2:.2f},{ry:.2f} 0 0 1 {x:.2f},{y + h - ry:.2f} Z"
        )
        top = f'<ellipse cx="{x + w/2:.2f}" cy="{y + ry:.2f}" rx="{w/2:.2f}" ry="{ry:.2f}" {fill_attr} {stroke_attr}/>'
        return f'<path d="{d}" {fill_attr} {stroke_attr}/>{top}'

    # Fallback: clean rectangle
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" {fill_attr} {stroke_attr}/>'


def _render_txbody(tx: ET.Element | None, x: float, y: float, w: float, h: float,
                   theme: dict[str, str], default_font: str) -> str:
    if tx is None:
        return ""
    bp = tx.find("a:bodyPr", NS)
    l_ins = int(bp.get("lIns", 91440)) / EMU_PER_PX if bp is not None else 9.6
    r_ins = int(bp.get("rIns", 91440)) / EMU_PER_PX if bp is not None else 9.6
    t_ins = int(bp.get("tIns", 45720)) / EMU_PER_PX if bp is not None else 4.8
    b_ins = int(bp.get("bIns", 45720)) / EMU_PER_PX if bp is not None else 4.8
    anchor = bp.get("anchor", "t") if bp is not None else "t"
    wrap = bp.get("wrap", "square") if bp is not None else "square"

    inner_x = x + l_ins
    inner_w = max(8.0, w - l_ins - r_ins)

    # Parse paragraphs into wrapped lines
    para_blocks: list[dict] = []
    for p_el in tx.findall("a:p", NS):
        ppr = p_el.find("a:pPr", NS)
        algn = ppr.get("algn", "l") if ppr is not None else "l"
        has_bullet = (ppr is not None and (ppr.find("a:buChar", NS) is not None or ppr.find("a:buAutoNum", NS) is not None))
        bullet_char = ""
        if ppr is not None and ppr.find("a:buChar", NS) is not None:
            bullet_char = ppr.find("a:buChar", NS).get("char", "•") + " "
        spc_bef = 0.0
        spc_aft = 0.0
        if ppr is not None:
            sb = ppr.find("a:spcBef/a:spcPts", NS)
            if sb is not None and sb.get("val"):
                spc_bef = (int(sb.get("val")) / 100.0) * (96.0 / 72.0)
            sa = ppr.find("a:spcAft/a:spcPts", NS)
            if sa is not None and sa.get("val"):
                spc_aft = (int(sa.get("val")) / 100.0) * (96.0 / 72.0)

        runs: list[dict] = []
        first_run = True
        for child in p_el:
            tag = child.tag.split("}")[-1]
            if tag == "br":
                runs.append({"text": "\n", "font_px": 16.0, "bold": False, "italic": False,
                             "color": "#000000", "font": default_font})
            elif tag in ("r", "fld"):
                t_el = child.find("a:t", NS)
                if t_el is None or t_el.text is None:
                    continue
                rpr = child.find("a:rPr", NS)
                sz_pt = int(rpr.get("sz", 1800)) / 100.0 if (rpr is not None and rpr.get("sz")) else 14.0
                font_px = sz_pt * (96.0 / 72.0)
                bold = (rpr is not None and rpr.get("b") == "1")
                italic = (rpr is not None and rpr.get("i") == "1")
                latin = rpr.find("a:latin", NS) if rpr is not None else None
                font = latin.get("typeface") if (latin is not None and latin.get("typeface")) else default_font
                if font.startswith("+"):
                    font = default_font
                clr, _ = _parse_color(rpr, theme)
                color = clr or "#000000"
                txt = t_el.text
                if first_run and has_bullet and bullet_char:
                    txt = bullet_char + txt
                first_run = False
                runs.append({
                    "text": txt, "font_px": font_px, "bold": bold,
                    "italic": italic, "color": color, "font": font,
                })
        if not runs:
            end_rpr = p_el.find("a:endParaRPr", NS)
            sz_pt = int(end_rpr.get("sz", 1400)) / 100.0 if (end_rpr is not None and end_rpr.get("sz")) else 12.0
            para_blocks.append({"algn": algn, "spc_bef": spc_bef, "spc_aft": spc_aft,
                                "lines": [[]], "empty_h": sz_pt * (96.0 / 72.0) * 1.15})
        else:
            wrapped = [runs] if wrap == "none" else _wrap_runs(runs, inner_w)
            para_blocks.append({"algn": algn, "spc_bef": spc_bef, "spc_aft": spc_aft,
                                "lines": wrapped, "empty_h": 0.0})

    # Compute total text height for vertical anchoring
    line_heights: list[tuple[dict, list[dict], float, float]] = []
    total_h = 0.0
    for pi, pb in enumerate(para_blocks):
        if pi > 0:
            total_h += pb["spc_bef"]
        for li, ln in enumerate(pb["lines"]):
            max_px = max((r["font_px"] for r in ln), default=pb["empty_h"] / 1.15)
            lh = max_px * 1.20 if ln else pb["empty_h"]
            line_heights.append((pb, ln, max_px, lh))
            total_h += lh
        if pi < len(para_blocks) - 1:
            total_h += pb["spc_aft"]

    avail_h = max(0.0, h - t_ins - b_ins)
    if anchor == "ctr":
        cur_y = y + t_ins + (avail_h - total_h) / 2.0
    elif anchor == "b":
        cur_y = y + h - b_ins - total_h
    else:
        cur_y = y + t_ins

    out: list[str] = []
    last_pb = None
    for pb, ln, max_px, lh in line_heights:
        if last_pb is not None and pb is not last_pb:
            cur_y += last_pb["spc_aft"] + pb["spc_bef"]
        last_pb = pb
        if ln:
            # Merge adjacent tokens that share identical styling so spaces never get dropped
            merged: list[dict] = []
            for r in ln:
                if merged and (
                    merged[-1]["font"] == r["font"]
                    and abs(merged[-1]["font_px"] - r["font_px"]) < 0.01
                    and merged[-1]["bold"] == r["bold"]
                    and merged[-1]["italic"] == r["italic"]
                    and merged[-1]["color"] == r["color"]
                ):
                    merged[-1]["text"] += r["text"]
                else:
                    merged.append(dict(r))

            baseline = cur_y + max_px * 0.90
            algn = pb["algn"]
            if len(merged) == 1:
                r = merged[0]
                if algn == "ctr":
                    tx_x, t_anchor = inner_x + inner_w / 2.0, "middle"
                elif algn == "r":
                    tx_x, t_anchor = inner_x + inner_w, "end"
                else:
                    tx_x, t_anchor = inner_x, "start"
                st = [
                    f"font-family:'{escape(r['font'])}', Arial, Helvetica, sans-serif",
                    f"font-size:{r['font_px']:.2f}px",
                    f"fill:{r['color']}",
                ]
                if r["bold"]:
                    st.append("font-weight:700")
                if r["italic"]:
                    st.append("font-style:italic")
                out.append(
                    f'<text x="{tx_x:.2f}" y="{baseline:.2f}" text-anchor="{t_anchor}" '
                    f'style="{";".join(st)}" xml:space="preserve">{escape(r["text"])}</text>'
                )
            else:
                # Position each styled run explicitly so both browsers & MuPDF align multi-run lines cleanly
                widths = [_measure_text_px(r["text"], r["font_px"], r["bold"]) for r in merged]
                line_w = sum(widths)
                if algn == "ctr":
                    rx = inner_x + (inner_w - line_w) / 2.0
                elif algn == "r":
                    rx = inner_x + inner_w - line_w
                else:
                    rx = inner_x
                for r, rw in zip(merged, widths):
                    st = [
                        f"font-family:'{escape(r['font'])}', Arial, Helvetica, sans-serif",
                        f"font-size:{r['font_px']:.2f}px",
                        f"fill:{r['color']}",
                    ]
                    if r["bold"]:
                        st.append("font-weight:700")
                    if r["italic"]:
                        st.append("font-style:italic")
                    out.append(
                        f'<text x="{rx:.2f}" y="{baseline:.2f}" text-anchor="start" '
                        f'style="{";".join(st)}" xml:space="preserve">{escape(r["text"])}</text>'
                    )
                    rx += rw
        cur_y += lh
    return "\n  ".join(out)


def _render_table(tbl: ET.Element, x: float, y: float, w: float, h: float,
                  theme: dict[str, str], default_font: str) -> str:
    cols = [int(gc.get("w", 0)) / EMU_PER_PX for gc in tbl.findall("a:tblGrid/a:gridCol", NS)]
    if not cols:
        return ""
    scale_x = w / sum(cols) if sum(cols) > 0 else 1.0
    cols = [c * scale_x for c in cols]
    out: list[str] = []
    cy = y
    for tr in tbl.findall("a:tr", NS):
        rh = int(tr.get("h", 300000)) / EMU_PER_PX
        cx = x
        for ci, tc in enumerate(tr.findall("a:tc", NS)):
            cw = cols[ci] if ci < len(cols) else cols[-1]
            tcpr = tc.find("a:tcPr", NS)
            fill_c, fill_op = _parse_color(tcpr, theme)
            f_attr = f'fill="{fill_c}" fill-opacity="{fill_op:.3f}"' if fill_c else 'fill="#FFFFFF"'
            out.append(f'<rect x="{cx:.2f}" y="{cy:.2f}" width="{cw:.2f}" height="{rh:.2f}" {f_attr} stroke="#CBD5E1" stroke-width="0.8"/>')
            txt = _render_txbody(tc.find("a:txBody", NS), cx, cy, cw, rh, theme, default_font)
            if txt:
                out.append(txt)
            cx += cw
        cy += rh
    return "\n  ".join(out)


def _render_chart(chart_xml: bytes, x: float, y: float, w: float, h: float,
                  theme: dict[str, str], default_font: str) -> str:
    root = ET.fromstring(chart_xml)
    plot = root.find(".//c:plotArea", NS)
    if plot is None:
        return ""
    palette = [f"#{theme.get(f'accent{i}', '0B77C5')}" for i in range(1, 7)]
    bar = plot.find("c:barChart", NS)
    line = plot.find("c:lineChart", NS)
    series_list = (bar.findall("c:ser", NS) if bar is not None else []) or (line.findall("c:ser", NS) if line is not None else [])
    if not series_list:
        return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#F8FAFC" stroke="#CBD5E1"/>'

    cats: list[str] = []
    data: list[tuple[str, list[float], str]] = []
    for si, ser in enumerate(series_list):
        name_el = ser.find(".//c:tx//c:v", NS)
        sname = name_el.text if (name_el is not None and name_el.text) else f"Series {si + 1}"
        if not cats:
            cats = [pt.text or "" for pt in ser.findall(".//c:cat//c:pt/c:v", NS)]
        vals = [float(pt.text) for pt in ser.findall(".//c:val//c:pt/c:v", NS) if pt.text]
        sppr = ser.find("c:spPr", NS)
        clr, _ = _parse_color(sppr, theme)
        data.append((sname, vals, clr or palette[si % len(palette)]))

    max_v = max((max(v) for _, v, _ in data if v), default=1.0)
    if max_v <= 0:
        max_v = 1.0
    pad_l, pad_r, pad_t, pad_b = 46.0, 16.0, 22.0, 34.0
    px, py, pw, ph = x + pad_l, y + pad_t, max(40.0, w - pad_l - pad_r), max(30.0, h - pad_t - pad_b)
    out = [
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#FFFFFF" stroke="none"/>',
        f'<line x1="{px:.2f}" y1="{py:.2f}" x2="{px:.2f}" y2="{py + ph:.2f}" stroke="#64748B" stroke-width="1"/>',
        f'<line x1="{px:.2f}" y1="{py + ph:.2f}" x2="{px + pw:.2f}" y2="{py + ph:.2f}" stroke="#64748B" stroke-width="1"/>',
    ]
    n_cat = max(len(cats), max((len(v) for _, v, _ in data), default=1))
    n_ser = len(data)
    if bar is not None:
        grp_w = pw / max(1, n_cat)
        bw = (grp_w * 0.72) / max(1, n_ser)
        for ci in range(n_cat):
            gx = px + ci * grp_w + grp_w * 0.14
            for si, (_, vals, clr) in enumerate(data):
                if ci < len(vals):
                    bh = (vals[ci] / max_v) * ph
                    bx = gx + si * bw
                    by = py + ph - bh
                    out.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{max(1.0, bw - 2):.2f}" height="{bh:.2f}" fill="{clr}"/>')
            lbl = cats[ci] if ci < len(cats) else str(ci + 1)
            out.append(
                f'<text x="{px + (ci + 0.5) * grp_w:.2f}" y="{py + ph + 16:.2f}" text-anchor="middle" '
                f'style="font-family:{default_font},Arial,sans-serif;font-size:11px;fill:#334155">{escape(lbl)}</text>'
            )
    elif line is not None:
        step = pw / max(1, n_cat - 1) if n_cat > 1 else pw
        for _, vals, clr in data:
            pts = [f"{px + i * step:.2f},{py + ph - (v / max_v) * ph:.2f}" for i, v in enumerate(vals)]
            if pts:
                out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{clr}" stroke-width="2.2"/>')
                for pt in pts:
                    cx, cy = pt.split(",")
                    out.append(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="{clr}"/>')
    return "\n  ".join(out)


def _render_element(el: ET.Element, zf: zipfile.ZipFile, rels: dict[str, str],
                    theme: dict[str, str], default_font: str,
                    defs: dict[str, str], ox: float = 0.0, oy: float = 0.0,
                    sx: float = 1.0, sy: float = 1.0) -> str:
    tag = el.tag.split("}")[-1]

    if tag == "grpSp":
        xfrm = el.find("p:grpSpPr/a:xfrm", NS)
        if xfrm is None:
            return ""
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        ch_off = xfrm.find("a:chOff", NS)
        ch_ext = xfrm.find("a:chExt", NS)
        gx = ox + (int(off.get("x", 0)) / EMU_PER_PX) * sx if off is not None else ox
        gy = oy + (int(off.get("y", 0)) / EMU_PER_PX) * sy if off is not None else oy
        gw = (int(ext.get("cx", 1)) / EMU_PER_PX) * sx if ext is not None else 1.0
        gh = (int(ext.get("cy", 1)) / EMU_PER_PX) * sy if ext is not None else 1.0
        cx0 = int(ch_off.get("x", 0)) / EMU_PER_PX if ch_off is not None else 0.0
        cy0 = int(ch_off.get("y", 0)) / EMU_PER_PX if ch_off is not None else 0.0
        cw = int(ch_ext.get("cx", 1)) / EMU_PER_PX if ch_ext is not None else gw
        ch = int(ch_ext.get("cy", 1)) / EMU_PER_PX if ch_ext is not None else gh
        nsx = gw / cw if cw else sx
        nsy = gh / ch if ch else sy
        parts = []
        for child in el:
            ctag = child.tag.split("}")[-1]
            if ctag in ("sp", "cxnSp", "pic", "grpSp", "graphicFrame"):
                parts.append(_render_element(child, zf, rels, theme, default_font, defs,
                                             gx - cx0 * nsx, gy - cy0 * nsy, nsx, nsy))
        return "\n  ".join(p for p in parts if p)

    if tag == "pic":
        xfrm = el.find("p:spPr/a:xfrm", NS)
        blip = el.find(".//a:blip", NS)
        if xfrm is None or blip is None:
            return ""
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        x = ox + (int(off.get("x", 0)) / EMU_PER_PX) * sx
        y = oy + (int(off.get("y", 0)) / EMU_PER_PX) * sy
        w = (int(ext.get("cx", 0)) / EMU_PER_PX) * sx
        h = (int(ext.get("cy", 0)) / EMU_PER_PX) * sy
        rid = blip.get(f"{{{NS['r']}}}embed")
        if rid and rid in rels and rels[rid] in zf.namelist():
            raw = zf.read(rels[rid])
            ext_name = Path(rels[rid]).suffix.lower().lstrip(".")
            mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                    "gif": "image/gif", "svg": "image/svg+xml"}.get(ext_name, "image/png")
            b64 = base64.b64encode(raw).decode("ascii")
            return f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" href="data:{mime};base64,{b64}" preserveAspectRatio="none"/>'
        return ""

    if tag == "graphicFrame":
        xfrm = el.find("p:xfrm", NS)
        if xfrm is None:
            return ""
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        x = ox + (int(off.get("x", 0)) / EMU_PER_PX) * sx
        y = oy + (int(off.get("y", 0)) / EMU_PER_PX) * sy
        w = (int(ext.get("cx", 0)) / EMU_PER_PX) * sx
        h = (int(ext.get("cy", 0)) / EMU_PER_PX) * sy
        tbl = el.find(".//a:tbl", NS)
        if tbl is not None:
            return _render_table(tbl, x, y, w, h, theme, default_font)
        ch_ref = el.find(".//c:chart", NS)
        if ch_ref is not None:
            rid = ch_ref.get(f"{{{NS['r']}}}id")
            if rid and rid in rels and rels[rid] in zf.namelist():
                return _render_chart(zf.read(rels[rid]), x, y, w, h, theme, default_font)
        return ""

    if tag not in ("sp", "cxnSp"):
        return ""

    sppr = el.find("p:spPr", NS)
    if sppr is None:
        return ""
    xfrm = sppr.find("a:xfrm", NS)
    if xfrm is None:
        return ""
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return ""

    x = ox + (int(off.get("x", 0)) / EMU_PER_PX) * sx
    y = oy + (int(off.get("y", 0)) / EMU_PER_PX) * sy
    w = (int(ext.get("cx", 0)) / EMU_PER_PX) * sx
    h = (int(ext.get("cy", 0)) / EMU_PER_PX) * sy
    rot = int(xfrm.get("rot", 0)) / 60000.0
    flip_h = xfrm.get("flipH") == "1"
    flip_v = xfrm.get("flipV") == "1"

    pg = sppr.find("a:prstGeom", NS)
    prst = pg.get("prst", "rect") if pg is not None else ("line" if tag == "cxnSp" else "rect")
    av_map: dict[str, int] = {}
    if pg is not None:
        for gd in pg.findall("a:avLst/a:gd", NS):
            fmla = gd.get("fmla", "")
            if fmla.startswith("val "):
                try:
                    av_map[gd.get("name", "adj")] = int(fmla[4:])
                except ValueError:
                    pass

    fill_c, fill_op = _parse_color(sppr, theme)
    fill_attr = f'fill="{fill_c}" fill-opacity="{fill_op:.3f}"' if fill_c else 'fill="none"'

    ln = sppr.find("a:ln", NS)
    stroke_c, stroke_op = _parse_color(ln, theme)
    stroke_w = (int(ln.get("w", 12700)) / EMU_PER_PT) * (96.0 / 72.0) if (ln is not None and ln.get("w")) else 1.33
    dash_el = ln.find("a:prstDash", NS) if ln is not None else None
    dash_val = DASH_MAP.get(dash_el.get("val", "solid")) if dash_el is not None else None
    if stroke_c and stroke_op > 0:
        stroke_parts = [f'stroke="{stroke_c}"', f'stroke-width="{stroke_w:.2f}"']
        if stroke_op < 0.999:
            stroke_parts.append(f'stroke-opacity="{stroke_op:.3f}"')
        if dash_val:
            stroke_parts.append(f'stroke-dasharray="{dash_val}"')
        stroke_attr = " ".join(stroke_parts)
    else:
        stroke_attr = 'stroke="none"'

    marker_attrs = ""
    if ln is not None and stroke_c:
        for end_tag, attr_name, orient in (("a:headEnd", "marker-start", "auto-start-reverse"),
                                           ("a:tailEnd", "marker-end", "auto")):
            end_el = ln.find(end_tag, NS)
            if end_el is not None and end_el.get("type", "none") not in ("none", ""):
                mid = f"arr_{stroke_c.lstrip('#')}_{end_el.get('type')}_{orient[0]}"
                if mid not in defs:
                    m_type = end_el.get("type")
                    if m_type == "oval":
                        shape_svg = f'<circle cx="5" cy="5" r="3.5" fill="{stroke_c}"/>'
                    else:
                        shape_svg = f'<path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="{stroke_c}"/>'
                    defs[mid] = (
                        f'<marker id="{mid}" viewBox="0 0 10 10" refX="7.5" refY="5" '
                        f'markerWidth="6.2" markerHeight="6.2" orient="{orient}">{shape_svg}</marker>'
                    )
                marker_attrs += f' {attr_name}="url(#{mid})"'

    pieces: list[str] = []
    if fill_c or (stroke_c and stroke_op > 0):
        pieces.append(_render_shape_geom(prst, x, y, w, h, av_map, fill_attr, stroke_attr,
                                         marker_attrs, flip_h=flip_h, flip_v=flip_v))
    tx_svg = _render_txbody(el.find("p:txBody", NS), x, y, w, h, theme, default_font)
    if tx_svg:
        pieces.append(tx_svg)

    body = "\n  ".join(pieces)
    if not body:
        return ""
    if abs(rot) > 0.01:
        cx, cy = x + w / 2.0, y + h / 2.0
        return f'<g transform="rotate({rot:.2f} {cx:.2f} {cy:.2f})">\n  {body}\n</g>'
    return body


def convert_pptx_to_svg(pptx_path: Path, out_dir: Path) -> int:
    svg_dir = out_dir / "svg"
    svg_dir.mkdir(parents=True, exist_ok=True)
    for old in svg_dir.glob("slide_*.svg"):
        old.unlink()

    with zipfile.ZipFile(pptx_path, "r") as zf:
        theme, default_font = _load_theme(zf)
        pres = ET.fromstring(zf.read("ppt/presentation.xml"))
        sld_sz = pres.find("p:sldSz", NS)
        cw = int(sld_sz.get("cx", 9144000)) / EMU_PER_PX if sld_sz is not None else 960.0
        ch = int(sld_sz.get("cy", 5143500)) / EMU_PER_PX if sld_sz is not None else 540.0
        pres_rels = _load_rels(zf, "ppt/presentation.xml")

        sld_ids = pres.findall("p:sldIdLst/p:sldId", NS)
        width_digits = max(2, len(str(len(sld_ids))))
        count = 0
        for idx, sld_id in enumerate(sld_ids, start=1):
            rid = sld_id.get(f"{{{NS['r']}}}id")
            if not rid or rid not in pres_rels:
                continue
            slide_path = pres_rels[rid]
            slide_root = ET.fromstring(zf.read(slide_path))
            slide_rels = _load_rels(zf, slide_path)

            bg_hex = "#FFFFFF"
            bg_pr = slide_root.find("p:cSld/p:bg/p:bgPr", NS)
            if bg_pr is not None:
                c, _ = _parse_color(bg_pr, theme)
                if c:
                    bg_hex = c

            defs: dict[str, str] = {}
            sp_tree = slide_root.find("p:cSld/p:spTree", NS)
            elements: list[str] = []
            if sp_tree is not None:
                for child in sp_tree:
                    ctag = child.tag.split("}")[-1]
                    if ctag in ("sp", "cxnSp", "pic", "grpSp", "graphicFrame"):
                        rendered = _render_element(child, zf, slide_rels, theme, default_font, defs)
                        if rendered:
                            elements.append(rendered)

            defs_block = f"<defs>\n  " + "\n  ".join(defs.values()) + "\n</defs>\n" if defs else ""
            svg = (
                f'<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cw:.0f} {ch:.0f}" '
                f'width="{cw:.0f}" height="{ch:.0f}">\n'
                f'{defs_block}'
                f'  <rect x="0" y="0" width="{cw:.0f}" height="{ch:.0f}" fill="{bg_hex}"/>\n'
                f'  ' + "\n  ".join(elements) + "\n"
                f'</svg>\n'
            )
            out_svg = svg_dir / f"slide_{idx:0{width_digits}d}.svg"
            out_svg.write_text(svg, encoding="utf-8")
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a native .pptx deck to per-slide vector SVGs.")
    parser.add_argument("pptx", type=Path, help="Input .pptx deck")
    parser.add_argument("-o", "--output", type=Path, required=True,
                        help="Output directory (SVGs are written to <output>/svg/slide_NN.svg)")
    args = parser.parse_args()
    n = convert_pptx_to_svg(args.pptx.resolve(), args.output.resolve())
    print(f"Converted {n} slides -> {args.output.resolve() / 'svg'}")


if __name__ == "__main__":
    main()
