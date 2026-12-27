"""Check that each scene ends on exactly the frame the next one starts from.

    video joins MODULE SceneA SceneB SceneC          # scenes as for ``video finish``
    video joins MODULE SceneA other_module:SceneB --quality 1080p30

For every pair of consecutive scenes, compares the true last frame of the first with the first
frame of the second, pixel by pixel. A join passes when almost no pixel differs strongly (what is
left is encoder noise). For a failing join it writes both frames side by side, with their
difference below, to ``<out>/joins/<A>--<B>.png``: Read it to see what jumps.

Common causes of a failing join: the scene ends on ``play()`` (Manim never draws an animation's
end state, so the last frame is one step short: end with ``self.wait(1 / config.frame_rate)``);
the camera or a figure is not exactly back where the next scene builds it; something faded out in
one scene and is built visible in the next.

Exits with status 1 when a join fails.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from finish_video import renders
from project import OUT, shown

STRONG = 60          # a colour difference above this (0-255) is a real change, not encoder noise
CLUSTERED = 3        # a pixel counts when at least this many of its 3x3 neighbourhood also differ:
                     # encoder noise is scattered single pixels, a jump is a run along every edge
NOISE_SHARE = 1e-5   # at most this share of clustered pixels (about 20 at 1080p)


def frame(video: Path, last: bool, target: Path) -> np.ndarray:
    if last:  # -update keeps overwriting the image, so the file ends as the true last frame
        cmd = ["ffmpeg", "-v", "error", "-y", "-sseof", "-1", "-i", str(video), "-update", "1", str(target)]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-frames:v", "1", str(target)]
    subprocess.run(cmd, check=True)
    return np.asarray(Image.open(target).convert("RGB"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("module", help="scene file name without .py")
    parser.add_argument("scenes", nargs="+", help="scene classes in order, or module:Scene")
    parser.add_argument("--quality", help="folder such as 1080p30; default: the newest holding every scene")
    args = parser.parse_args()
    if len(args.scenes) < 2:
        raise SystemExit("give at least two scenes")

    videos = renders(args.module, args.scenes, args.quality)
    folder = OUT / "joins"
    folder.mkdir(parents=True, exist_ok=True)
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for a, b in zip(videos, videos[1:]):
            end = frame(a, True, Path(tmp) / "a.png")
            start = frame(b, False, Path(tmp) / "b.png")
            name = f"{a.stem} -> {b.stem}"
            if end.shape != start.shape:
                print(f"FAIL {name}: sizes differ ({end.shape[1]}x{end.shape[0]} vs {start.shape[1]}x{start.shape[0]})")
                failed += 1
                continue
            diff = np.abs(end.astype(int) - start.astype(int)).max(axis=2)
            strong = diff > STRONG
            padded = np.pad(strong, 1).astype(np.uint8)
            near = sum(padded[1 + dy: padded.shape[0] - 1 + dy, 1 + dx: padded.shape[1] - 1 + dx]
                       for dy in (-1, 0, 1) for dx in (-1, 0, 1))
            clustered = strong & (near >= CLUSTERED + 1)
            count = int(clustered.sum())
            if count <= NOISE_SHARE * strong.size:
                print(f"ok   {name}: {count} px differ ({int(strong.sum())} with noise)")
                continue
            failed += 1
            ys, xs = np.nonzero(clustered)
            h, w = strong.shape
            sheet = Image.new("RGB", (w * 2, h * 2), "white")
            sheet.paste(Image.fromarray(end), (0, 0))
            sheet.paste(Image.fromarray(start), (w, 0))
            mask = np.where(clustered, 0, 255).astype(np.uint8)
            sheet.paste(Image.fromarray(mask).convert("RGB"), (w // 2, h))
            out = folder / f"{a.stem}--{b.stem}.png"
            sheet.resize((w, h)).save(out)
            print(f"FAIL {name}: {count} px differ, within x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}"
                  f" (of {w}x{h}); see {shown(out)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
