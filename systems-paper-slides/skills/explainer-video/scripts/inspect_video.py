"""Frames from a rendered video, laid out as a contact sheet for review.

    video inspect VIDEO.mp4                 # every narration line twice, if a timing report exists
    video inspect VIDEO.mp4 --at 7 --at 81.5
    video inspect VIDEO.mp4 --timing <out>/Scene-timing.json
    video inspect VIDEO.mp4 --count 12      # 12 frames, evenly spaced

``--timing`` takes the JSON ``VoiceScene.finish`` writes (by default <out>/<video>-timing.json,
when it exists and no times are given) and samples each narration line twice: just after its
visuals start and at its midpoint, where transitions are usually under way. Frames are decoded from the file itself, at the requested times, so the sheet
shows what a viewer sees. Writes <out>/inspect/<video>/ with the PNGs, sheet-N.png
(at most 9 frames each) and report.json (requested times, the file's hash and its
duration, resolution and streams). The tool does no visual judgement: read the sheets.
Needs ffmpeg and Pillow (the video venv has both).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from project import OUT, shown


def probe(video: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    streams = data.get("streams", [])
    vid = next((s for s in streams if s.get("codec_type") == "video"), {})
    return {"duration_s": float(data["format"]["duration"]), "width": vid.get("width"), "height": vid.get("height"),
            "frame_rate": vid.get("r_frame_rate"), "streams": sorted(s.get("codec_type") for s in streams)}


def times_from_timing(path: Path, duration: float) -> list[float]:
    times = []
    for line in json.loads(path.read_text()):
        start, length = line["start_s"], max(line["narration_s"], line["animation_s"])
        times += [start + 0.6, start + length / 2]
    return [t for t in times if t < duration]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", type=Path)
    parser.add_argument("--at", type=float, action="append", default=[], help="a time in seconds (repeatable)")
    parser.add_argument("--timing", type=Path, help="VoiceScene timing JSON: sample each line twice")
    parser.add_argument("--count", type=int, help="this many evenly spaced frames (default 12 when there is nothing to sample)")
    parser.add_argument("--width", type=int, default=854, help="frame width in the sheet (854 = 480p)")
    args = parser.parse_args()

    info = probe(args.video)
    duration = info["duration_s"]
    times = list(args.at)
    default_timing = OUT / f"{args.video.stem}-timing.json"
    if not args.timing and not times and args.count is None and default_timing.exists():
        args.timing = default_timing
    if args.timing:
        times += times_from_timing(args.timing, duration)
    if not times:
        count = args.count or 12
        times = [duration * (i + 0.5) / count for i in range(count)]
    times = sorted({round(t, 2) for t in times if 0 <= t < duration})

    out = OUT / "inspect" / args.video.stem
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    frames = []
    for t in times:
        png = out / f"t{t:07.2f}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", str(args.video), "-frames:v", "1",
                        "-vf", f"scale={args.width}:-2", str(png)], check=True)
        frames.append((t, png))

    sheets = []
    for n in range(0, len(frames), 9):
        chunk = [(t, Image.open(png)) for t, png in frames[n:n + 9]]
        w, h = chunk[0][1].size
        cols = min(3, len(chunk))
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w, rows * h), "white")
        draw = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(chunk):
            x, y = (i % cols) * w, (i // cols) * h
            sheet.paste(im, (x, y))
            draw.rectangle([x, y, x + w - 1, y + h - 1], outline="black")
            draw.rectangle([x, y, x + 64, y + 18], fill="black")
            draw.text((x + 4, y + 3), f"{int(t // 60)}:{t % 60:05.2f}", fill="white")
        path = out / f"sheet-{n // 9 + 1}.png"
        sheet.save(path)
        sheets.append(shown(path))

    digest = hashlib.sha256(args.video.read_bytes()).hexdigest()[:16]
    report = {"video": str(args.video), "sha256": digest, **info, "times_s": times, "sheets": sheets}
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("duration_s", "width", "height", "streams", "sheets")}))


if __name__ == "__main__":
    main()
