"""Inspect a generated .pptx deck with a 480p contact-sheet & geometry loop.

Combines:
1. OOXML schema validation (`scripts/office/validate.py`)
2. 480p (`854x480`) readability + `3x3` contact sheets (`<out>/inspect/<deck>/sheet-N.png`)
   stamped with `S03 | 18w | 52s`
3. Layout & visual-language gates (`references/visual-language.md` & `references/review.md`):
   - On-screen word budget (`max_slide_words`, default 28 on live slides: labels + claim title only)
   - Minimum font size (`min_size`, default 11.5 pt so labels stay legible at 480p)
   - Canvas margin bounds, font-metric text overflow, and unintended sibling shape overlaps
   - Continuity ("joins") check: shared visual anchors carried across consecutive slides in a part

Usage:
    talk inspect Talk_15min.pptx
    talk inspect Talk_15min.pptx --max-words 28 --main-slides 15
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from talk_project import OUT, ROOT, setting, shown

EMU_PER_INCH = 914400.0
DPI = 160  # 1600 x 900 base render -> downsampled to 854 x 480 (480p) in 3x3 sheets
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[.'’×+–/-][A-Za-z0-9]+)*")

FONT_REG = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]
FONT_BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def load_font(px: float, bold: bool = False):
    for p in (FONT_BOLD if bold else FONT_REG):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, max(8, int(round(px))))
            except Exception:
                pass
    return ImageFont.load_default()


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font, max_w_px: float) -> list[str]:
    lines = []
    for raw in text.split("\n"):
        if not raw:
            lines.append("")
            continue
        words = raw.split(" ")
        cur = words[0]
        for w in words[1:]:
            cand = cur + " " + w
            bbox = draw.textbbox((0, 0), cand, font=font)
            if (bbox[2] - bbox[0]) <= max_w_px:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def box_contains(outer: tuple[float, float, float, float], inner: tuple[float, float, float, float], tol: float = 0.04) -> bool:
    return (
        outer[0] - tol <= inner[0]
        and outer[1] - tol <= inner[1]
        and outer[2] + tol >= inner[2]
        and outer[3] + tol >= inner[3]
    )


def box_overlap_area(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ix0, iy0 = max(a[0], b[0]), max(a[1], b[1])
    ix1, iy1 = min(a[2], b[2]), min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    return (ix1 - ix0) * (iy1 - iy0)


def run_ooxml_validate(deck: Path) -> tuple[bool, str]:
    candidates = [
        Path(__file__).resolve().parent / "office" / "validate.py",
        Path(__file__).resolve().parents[2] / "pptx" / "scripts" / "office" / "validate.py",
    ]
    validator = next((c for c in candidates if c.exists()), None)
    if validator is None:
        return True, "validate.py not found; skipped"
    proc = subprocess.run([sys.executable, str(validator), str(deck)], capture_output=True, text=True)
    msg = (proc.stdout + proc.stderr).strip()
    return proc.returncode == 0, msg


def parse_slide_range(spec: str | None, total: int) -> set[int] | None:
    if not spec:
        return None
    spec = spec.strip()
    if "-" not in spec:
        n = int(spec)
        return {n}
    first, _, last = spec.partition("-")
    lo = int(first) if first else 1
    hi = int(last) if last else total
    return set(range(max(1, lo), min(total, hi) + 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--slides", help="inspect only a slide slice, e.g. 7-8, 7, 7-, -4 (<0.5s fast loop)")
    parser.add_argument("--max-words", type=int, default=int(setting("target", "max_slide_words", 28)))
    parser.add_argument("--main-slides", type=int, default=int(setting("target", "main_slides", 15)))
    parser.add_argument("--min-font", type=float, default=float(setting("type", "min_size", 11.5)))
    parser.add_argument("--width", type=int, default=854, help="480p frame width inside 3x3 sheets")
    args = parser.parse_args()

    deck = (ROOT / args.deck).resolve() if not args.deck.is_absolute() else args.deck.resolve()
    ok_xml, xml_msg = (True, "skipped for slice") if args.slides else run_ooxml_validate(deck)

    notes_path = OUT / "storyboard_notes.json"
    notes_meta = json.loads(notes_path.read_text()) if notes_path.exists() else {}

    prs = Presentation(str(deck))
    selected = parse_slide_range(args.slides, len(prs.slides))
    sw = prs.slide_width / EMU_PER_INCH
    sh = prs.slide_height / EMU_PER_INCH

    folder_name = f"{deck.stem}-slides-{args.slides}" if args.slides else deck.stem
    inspect_dir = OUT / "inspect" / folder_name
    inspect_dir.mkdir(parents=True, exist_ok=True)
    for old in inspect_dir.glob("*.png"):
        old.unlink()

    hard_errors: list[str] = []
    warnings: list[str] = []
    if not ok_xml:
        hard_errors.append(f"OOXML validation failed: {xml_msg}")

    slide_stats: list[dict] = []
    rendered_frames: list[tuple[int, int, float, Path]] = []
    prev_tokens: set[str] = set()

    for idx, slide in enumerate(prs.slides, start=1):
        if selected is not None and idx not in selected:
            continue
        img = Image.new("RGB", (int(sw * DPI), int(sh * DPI)), (255, 255, 255))
        draw = ImageDraw.Draw(img)

        words_on_slide: list[str] = []
        content_boxes: list[tuple[str, tuple[float, float, float, float], bool]] = []

        for shape in slide.shapes:
            x = shape.left / EMU_PER_INCH
            y = shape.top / EMU_PER_INCH
            w = shape.width / EMU_PER_INCH
            h = shape.height / EMU_PER_INCH
            rect = (x, y, x + w, y + h)

            if x < -0.06 or y < -0.06 or (x + w) > sw + 0.06 or (y + h) > sh + 0.06:
                hard_errors.append(f"Slide {idx}: shape '{shape.name}' outside canvas ({x:.2f},{y:.2f},{w:.2f},{h:.2f})")

            px0, py0, px1, py1 = int(x * DPI), int(y * DPI), int((x + w) * DPI), int((y + h) * DPI)

            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                content_boxes.append((f"Image:{shape.name}", rect, False))
                try:
                    pic = Image.open(io.BytesIO(shape.image.blob)).convert("RGBA")
                    pic_resized = pic.resize((max(1, px1 - px0), max(1, py1 - py0)), Image.Resampling.LANCZOS)
                    img.paste(pic_resized, (px0, py0), pic_resized)
                except Exception as exc:
                    hard_errors.append(f"Slide {idx}: failed to decode picture '{shape.name}': {exc}")
            elif shape.has_chart:
                content_boxes.append((f"Chart:{shape.name}", rect, False))
                draw.rectangle([px0, py0, px1, py1], fill=(248, 250, 252), outline=(37, 99, 235), width=2)
                cfont = load_font(16, bold=True)
                draw.text((px0 + 14, py0 + 12), "[Native Chart]", fill=(31, 78, 121), font=cfont)
                sfont = load_font(13, bold=False)
                y_cur = py0 + 40
                for s in shape.chart.series:
                    vals = ", ".join(f"{v}" for v in list(s.values)[:6])
                    draw.text((px0 + 14, y_cur), f"• {s.name}: [{vals}]", fill=(30, 41, 59), font=sfont)
                    words_on_slide.extend(WORD_RE.findall(s.name))
                    y_cur += 22
            elif shape.has_table:
                content_boxes.append((f"Table:{shape.name}", rect, False))
                tbl = shape.table
                col_ws = [c.width / EMU_PER_INCH * DPI for c in tbl.columns]
                row_hs = [r.height / EMU_PER_INCH * DPI for r in tbl.rows]
                cy = py0
                for r_i, row in enumerate(tbl.rows):
                    cx = px0
                    rh = row_hs[r_i]
                    for c_i, cell in enumerate(row.cells):
                        cw = col_ws[c_i]
                        fill_c = (31, 78, 121) if r_i == 0 else (255, 255, 255)
                        txt_c = (255, 255, 255) if r_i == 0 else (30, 41, 59)
                        draw.rectangle([int(cx), int(cy), int(cx + cw), int(cy + rh)], fill=fill_c, outline=(203, 213, 225), width=1)
                        c_txt = cell.text.strip()
                        words_on_slide.extend(WORD_RE.findall(c_txt))
                        pt = 13.5
                        for p in cell.text_frame.paragraphs:
                            for run in p.runs:
                                if run.font.size:
                                    pt = run.font.size.pt
                                    break
                        fnt = load_font(pt * DPI / 72.0, bold=(r_i == 0))
                        wlines = wrap_lines(draw, c_txt, fnt, max(20, cw - 12))
                        lh = (pt * DPI / 72.0) * 1.22
                        tot_h = len(wlines) * lh
                        if tot_h > rh * 1.12:
                            hard_errors.append(f"Slide {idx}: table cell ({r_i},{c_i}) overflow ({tot_h/DPI:.2f}\" > {rh/DPI:.2f}\")")
                        ty = cy + max(2, (rh - tot_h) / 2)
                        for ln in wlines:
                            draw.text((int(cx + 6), int(ty)), ln, fill=txt_c, font=fnt)
                            ty += lh
                        cx += cw
                    cy += rh
            else:
                has_txt = bool(shape.has_text_frame and shape.text_frame.text.strip())
                is_auto = shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
                if is_auto:
                    fill_rgb = (241, 245, 249)
                    line_rgb = (148, 163, 184)
                    try:
                        if shape.fill.type == 1 and shape.fill.fore_color and shape.fill.fore_color.type == 1:
                            rgb = shape.fill.fore_color.rgb
                            fill_rgb = (rgb[0], rgb[1], rgb[2])
                    except Exception:
                        pass
                    try:
                        if shape.line and shape.line.color and shape.line.color.type == 1 and shape.line.color.rgb:
                            lrgb = shape.line.color.rgb
                            line_rgb = (lrgb[0], lrgb[1], lrgb[2])
                    except Exception:
                        pass
                    if (py1 - py0) <= 18 or (px1 - px0) <= 18:
                        draw.rectangle([px0, py0, px1, py1], fill=fill_rgb, outline=line_rgb, width=1)
                    else:
                        draw.rounded_rectangle([px0, py0, px1, py1], radius=10, fill=fill_rgb, outline=line_rgb, width=2)

                if has_txt:
                    raw_txt = shape.text_frame.text.strip()
                    # Ignore slide-number placeholder when counting words
                    if not (raw_txt.isdigit() and x > 8.5 and y > 4.9):
                        words_on_slide.extend(WORD_RE.findall(raw_txt))
                    content_boxes.append((raw_txt.replace("\n", " ")[:32], rect, is_auto))

                    tf = shape.text_frame
                    total_px_h = 0.0
                    ty = py0 + 2
                    for p in tf.paragraphs:
                        p_txt = p.text
                        if not p_txt.strip():
                            total_px_h += 8.0
                            ty += 8.0
                            continue
                        pt = 16.0
                        bold = False
                        for run in p.runs:
                            if run.font.size:
                                pt = run.font.size.pt
                            if run.font.bold:
                                bold = True
                            if run.font.size:
                                break
                        if pt < args.min_font and not (raw_txt.isdigit() and x > 8.5):
                            warnings.append(f"Slide {idx}: small font {pt:.1f}pt (< {args.min_font}pt) in '{p_txt[:35]}'")
                        px_size = pt * DPI / 72.0
                        fnt = load_font(px_size, bold=bold)
                        avail_w = max(20, (px1 - px0) - 8)
                        wlines = wrap_lines(draw, p_txt, fnt, avail_w)
                        lh = px_size * 1.24
                        space_after = (p.space_after.pt * DPI / 72.0) if p.space_after else 0.0
                        total_px_h += len(wlines) * lh + space_after
                        txt_col = (30, 41, 59)
                        try:
                            for run in p.runs:
                                if run.font.color and run.font.color.type == 1 and run.font.color.rgb:
                                    rgb = run.font.color.rgb
                                    txt_col = (rgb[0], rgb[1], rgb[2])
                                    break
                        except Exception:
                            pass
                        for ln in wlines:
                            draw.text((px0 + 4, int(ty)), ln, fill=txt_col, font=fnt)
                            ty += lh
                        ty += space_after

                    box_px_h = max(1, py1 - py0)
                    if total_px_h > box_px_h * 1.09:
                        hard_errors.append(
                            f"Slide {idx}: text overflow ({total_px_h/DPI:.2f}\" > {h:.2f}\") in '{raw_txt.replace(chr(10), ' ')[:45]}'"
                        )
                elif is_auto and (w * h) > 0.04:
                    content_boxes.append((f"Shape:{shape.name}", rect, True))

        # Check unintended sibling overlaps (ignore intentional container backgrounds that enclose inner items)
        for i in range(len(content_boxes)):
            la, ra, _ = content_boxes[i]
            area_a = max(1e-4, (ra[2] - ra[0]) * (ra[3] - ra[1]))
            for j in range(i + 1, len(content_boxes)):
                lb, rb, _ = content_boxes[j]
                if box_contains(ra, rb) or box_contains(rb, ra):
                    continue
                ov = box_overlap_area(ra, rb)
                area_b = max(1e-4, (rb[2] - rb[0]) * (rb[3] - rb[1]))
                if ov > 0.04 and (ov / min(area_a, area_b)) > 0.15:
                    hard_errors.append(f"Slide {idx}: overlap ({ov:.2f} sq.in) between '{la}' and '{lb}'")

        w_count = len(words_on_slide)
        if idx <= args.main_slides and w_count > args.max_words:
            warnings.append(
                f"Slide {idx}: {w_count} words on screen (> {args.max_words} max; move sentences to narration!)"
            )

        has_notes = bool(slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip())
        if idx <= args.main_slides and not has_notes:
            warnings.append(f"Slide {idx}: missing speaker notes")

        cur_tokens = {tok.lower() for tok in words_on_slide if len(tok) >= 4}
        shared_anchors = sorted(prev_tokens & cur_tokens)[:5] if idx > 1 else []
        prev_tokens = cur_tokens

        note_sec = notes_meta.get(str(idx), {}).get("seconds", 0.0)
        png_path = inspect_dir / f"slide_{idx:02d}.png"
        img.save(png_path)
        rendered_frames.append((idx, w_count, note_sec, png_path))
        slide_stats.append({
            "slide": idx,
            "words_on_screen": w_count,
            "speech_seconds": note_sec,
            "has_notes": has_notes,
            "shared_anchors_from_prev": shared_anchors,
        })

    # Compose 3x3 480p contact sheets (exact explainer-video `inspect_video.py` format!)
    sheets = []
    badge_font = load_font(13, bold=True)
    frame_w = args.width
    frame_h = int(round(frame_w * sh / sw))
    for n in range(0, len(rendered_frames), 9):
        chunk = rendered_frames[n: n + 9]
        cols = min(3, len(chunk))
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * frame_w, rows * frame_h), "white")
        sdraw = ImageDraw.Draw(sheet)
        for i, (s_idx, wc, sec, png) in enumerate(chunk):
            im = Image.open(png).resize((frame_w, frame_h), Image.Resampling.LANCZOS)
            ox, oy = (i % cols) * frame_w, (i // cols) * frame_h
            sheet.paste(im, (ox, oy))
            sdraw.rectangle([ox, oy, ox + frame_w - 1, oy + frame_h - 1], outline=(30, 41, 59), width=1)
            stamp = f"S{s_idx:02d} | {wc}w" + (f" | {round(sec)}s" if sec else "")
            sdraw.rectangle([ox, oy, ox + 122, oy + 21], fill=(15, 23, 42))
            sdraw.text((ox + 5, oy + 3), stamp, fill=(255, 255, 255), font=badge_font)
        sheet_path = inspect_dir / f"sheet-{n // 9 + 1}.png"
        sheet.save(sheet_path)
        sheets.append(shown(sheet_path))

    live_words = [s["words_on_screen"] for s in slide_stats if s["slide"] <= args.main_slides]
    med_words = sorted(live_words)[len(live_words) // 2] if live_words else 0
    avg_words = round(sum(live_words) / max(1, len(live_words)), 1)

    report = {
        "deck": str(deck),
        "sha256": hashlib.sha256(deck.read_bytes()).hexdigest()[:16],
        "slides_total": len(prs.slides),
        "main_slides": args.main_slides,
        "ooxml_valid": ok_xml,
        "live_words_avg": avg_words,
        "live_words_median": med_words,
        "live_words_max": max(live_words) if live_words else 0,
        "max_words_budget": args.max_words,
        "sheets": sheets,
        "hard_errors": hard_errors,
        "warnings": warnings,
        "slides": slide_stats,
    }
    (inspect_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")

    print(json.dumps({
        "ooxml_valid": ok_xml,
        "slides": len(prs.slides),
        "live_words_avg": avg_words,
        "live_words_median": med_words,
        "live_words_max": report["live_words_max"],
        "hard_errors": len(hard_errors),
        "warnings": len(warnings),
        "sheets": sheets,
    }, indent=2))
    for e in hard_errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARN:  {w}")

    sys.exit(1 if hard_errors else 0)


if __name__ == "__main__":
    main()
