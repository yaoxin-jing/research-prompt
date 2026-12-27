"""Package a rendered explainer: scenes joined, soft subtitles in, a stable name out.

    video finish my_topic MyTopic                        # newest quality
    video finish my_topic MyTopic --quality 1080p30
    video finish my_topic PartOne PartTwo PartThree      # scenes joined in this order
    video finish my_topic part_one:PartOne part_two:PartTwo   # scenes from several files

Finds <out>/videos/<module>/<quality>/<Scene>.mp4 for each scene, and the .srt Manim
wrote beside it. Several scenes are joined in the order given and their subtitles shifted to
match. The picture is copied, not re-encoded. The sound is rebuilt: each scene's audio is padded
to the length of its picture before joining, because Manim ends a scene's audio at its last
sound, and scenes joined as they are play each later scene's narration a little earlier. The subtitles are muxed in as a selectable
track (players can turn them on or off; nothing is burnt in), and the result is written to
<out>/<module with dashes>.mp4 and .srt. Without --quality, it takes the newest
quality folder that holds every scene. Prints the result's duration, resolution and streams.

Before joining, it checks that every narration line is in each scene's audio where the scene's
timing report (<out>/<Scene>-timing.json) puts it, and that the clock the sounds were
placed on ran as long as the picture (<Scene>-length.txt). It stops if either fails.

--loudness also levels the narration to -16 LUFS (two-pass EBU R128, true peak -1.5 dB), the
level online players expect.

Each scene becomes a chapter, named by its ``chapter`` attribute (default: the class name, split
into words), so players can jump between parts. Beside the video goes ``<name>.index.txt``: one
row per narration line with its time in the final video, its scene and its line number. When
someone says "at 7:20 the label overlaps", the index names the scene and the line to look at.
"""

from __future__ import annotations

import argparse
import array
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from project import AUDIO, OUT, VIDEOS, shown
FRAME = 160  # samples per loudness frame at 8 kHz: 20 ms
STAMP = re.compile(r"(\d+):(\d+):(\d+),(\d+)")


def probe(video: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                          "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def renders(module: str, scenes: list[str], quality: str | None) -> list[Path]:
    """Each scene's video. A scene is ``Scene`` (in ``module``) or ``other_module:Scene``, so parts
    kept in separate scene files join into one video. Without ``quality``, the quality whose
    files are newest among those every scene has."""
    specs = [scene.split(":", 1) if ":" in scene else (module, scene) for scene in scenes]
    qualities = None
    for mod, _ in specs:
        names = {p.name for p in (VIDEOS / mod).glob("*") if p.is_dir()}
        qualities = names if qualities is None else qualities & names
    options = [quality] if quality else sorted(qualities or [])
    found = [[VIDEOS / mod / q / f"{scene}.mp4" for mod, scene in specs] for q in options]
    found = [paths for paths in found if all(path.exists() for path in paths)]
    if not found:
        raise SystemExit(f"no quality folder holds every scene of {scenes} under {VIDEOS}")
    return max(found, key=lambda paths: min(path.stat().st_mtime for path in paths))


def loudness(source: Path) -> list[float]:
    """The audio of ``source`` as one RMS value per 20 ms."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(source), "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    samples = array.array("h", raw[:len(raw) // 2 * 2])
    return [math.sqrt(sum(x * x for x in samples[i:i + FRAME]) / FRAME) for i in range(0, len(samples) - FRAME + 1, FRAME)]


def likeness(a: list[float], b: list[float]) -> float:
    """The correlation of two loudness curves: near 1 when one is the other, with or without effects on top."""
    n = min(len(a), len(b))
    if n < 10:
        return 0.0
    ma, mb = sum(a[:n]) / n, sum(b[:n]) / n
    da, db = [x - ma for x in a[:n]], [y - mb for y in b[:n]]
    return sum(x * y for x, y in zip(da, db)) / (math.sqrt(sum(x * x for x in da) * sum(y * y for y in db)) or 1.0)


def missing_narration(videos: list[Path]) -> list[str]:
    """The narration lines that a scene's timing report expects and its audio does not hold. Manim
    can drop a sound without an error (see the skill's Manim pitfalls), so each line is looked for."""
    missing = []
    for video in videos:
        report = OUT / f"{video.stem}-timing.json"
        lines = [line for line in json.loads(report.read_text()) if "audio" in line] if report.exists() else []
        if not lines:
            print(f"narration not checked for {video.stem}: no timing report with audio names (render it again)")
            continue
        track = loudness(video)
        for line in lines:
            if not (AUDIO / line["audio"]).exists():
                continue
            spoken = loudness(AUDIO / line["audio"])
            start = round((line["start_s"] + line["narration_s"]) * 8000 / FRAME) - len(spoken)  # the line ends on time
            if max(likeness(track[max(start + shift, 0):start + shift + len(spoken)], spoken) for shift in range(-4, 5)) < 0.6:
                missing.append(f"{video.stem} at {line['start_s']:.1f} s: {line['text'][:70]}")
    return missing


def picture_seconds(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout
    return float(out.split()[0])


def soundtrack(videos: list[Path], folder: Path) -> Path:
    """The scenes' audio as one WAV, each scene padded (or cut) to the exact length of its picture."""
    parts = []
    for i, video in enumerate(videos):
        parts.append(folder / f"sound-{i}.wav")
        samples = round(picture_seconds(video) * 48000)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-af",
                        f"aresample=48000,apad,atrim=end_sample={samples}", "-ac", "2", "-c:a", "pcm_s16le", str(parts[-1])],
                       check=True)
    if len(parts) == 1:
        return parts[0]
    listing = folder / "sounds.txt"
    listing.write_text("".join(f"file '{part}'\n" for part in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy",
                    str(folder / "sound.wav")], check=True)
    return folder / "sound.wav"


def out_of_step(videos: list[Path]) -> list[str]:
    """The scenes whose sound clock and picture differ in length by more than a frame or two."""
    drifted = []
    for video in videos:
        clock = OUT / f"{video.stem}-length.txt"
        if clock.exists() and abs(float(clock.read_text()) - picture_seconds(video)) > 0.07:
            drifted.append(f"{video.stem}: clock {float(clock.read_text()):.2f} s, picture {picture_seconds(video):.2f} s")
    return drifted


def levelled(sound: Path, target: Path, lufs: float = -16.0) -> Path:
    """``sound`` normalised to ``lufs`` (measured first, then applied linearly)."""
    goal = f"loudnorm=I={lufs}:TP=-1.5:LRA=11"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(sound), "-af", f"{goal}:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    measured = (f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
                f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sound), "-af", f"{goal}:{measured}", "-ar", "48000",
                    "-c:a", "pcm_s16le", str(target)], check=True)
    print(f"loudness: {m['input_i']} LUFS (true peak {m['input_tp']} dB) levelled to {lufs} LUFS")
    return target


def shifted(srt: str, offset_s: float) -> list[tuple[str, str]]:
    """The entries of ``srt`` as (timing line, text), each stamp moved by ``offset_s``."""

    def move(match: re.Match) -> str:
        h, m, s, ms = map(int, match.groups())
        total = round((h * 3600 + m * 60 + s) * 1000 + ms + offset_s * 1000)
        return f"{total // 3600000:02d}:{total // 60000 % 60:02d}:{total // 1000 % 60:02d},{total % 1000:03d}"

    entries = []
    for block in re.split(r"\n\s*\n", srt.strip()):
        lines = block.splitlines()
        if len(lines) >= 2 and "-->" in lines[1]:
            entries.append((STAMP.sub(move, lines[1]), "\n".join(lines[2:])))
    return entries


def chapter_name(video: Path) -> str:
    """The scene's chapter name from its timing report, else its class name split into words."""
    report = OUT / f"{video.stem}-timing.json"
    lines = json.loads(report.read_text()) if report.exists() else []
    if lines and lines[0].get("chapter") and lines[0]["chapter"] != video.stem:
        return lines[0]["chapter"]
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", video.stem)


def clock(seconds: float) -> str:
    whole = int(seconds)
    return f"{whole // 3600}:{whole // 60 % 60:02d}:{whole % 60:02d}" if whole >= 3600 else f"{whole // 60}:{whole % 60:02d}"


def index_rows(videos: list[Path], starts: list[float]) -> list[str]:
    """One row per narration line: its time in the joined video, its scene and line number, its text."""
    rows = []
    for video, offset in zip(videos, starts):
        report = OUT / f"{video.stem}-timing.json"
        rows.append(f"{clock(offset)}  == {video.stem}: {chapter_name(video)}")
        for n, line in enumerate(json.loads(report.read_text()) if report.exists() else [], 1):
            rows.append(f"{clock(offset + line['start_s'])}  {video.stem} line {line.get('line', n)}: {line['text']}")
    return rows


def chapters(videos: list[Path], starts: list[float], end: float) -> str:
    """The chapters as an FFMETADATA file, one per scene."""
    text = ";FFMETADATA1\n"
    for i, (video, start) in enumerate(zip(videos, starts)):
        stop = starts[i + 1] if i + 1 < len(starts) else end
        title = chapter_name(video).replace("=", "\\=").replace(";", "\\;").replace("#", "\\#")
        text += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(start * 1000)}\nEND={round(stop * 1000)}\ntitle={title}\n"
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("module", help="scene file name without .py, for example my_topic")
    parser.add_argument("scenes", nargs="+", help="scene classes, in order, for example MyTopic, or module:Scene for a scene in another file")
    parser.add_argument("--quality", help="folder such as 1080p30; default: the newest holding every scene")
    parser.add_argument("--loudness", action="store_true", help="level the narration to -16 LUFS (re-encodes the audio)")
    args = parser.parse_args()

    videos = renders(args.module, args.scenes, args.quality)
    if missing := missing_narration(videos):
        raise SystemExit("narration missing from the audio (render these scenes again):\n  " + "\n  ".join(missing))
    if drifted := out_of_step(videos):
        raise SystemExit("sound and picture out of step (render with --disable_caching):\n  " + "\n  ".join(drifted))
    target = OUT / f"{args.module.replace('_', '-')}.mp4"
    entries, offset, starts = [], 0.0, []
    for video in videos:
        starts.append(offset)
        srt = video.with_suffix(".srt")
        if srt.exists():
            entries += shifted(srt.read_text(), offset)
        offset += float(probe(video)["format"]["duration"])

    with tempfile.TemporaryDirectory() as tmp:
        picture = videos[0]
        if len(videos) > 1:
            listing = Path(tmp) / "scenes.txt"
            listing.write_text("".join(f"file '{video}'\n" for video in videos))
            picture = Path(tmp) / "picture.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
                            "-an", "-c", "copy", str(picture)], check=True)
        sound = soundtrack(videos, Path(tmp))
        if args.loudness:
            sound = levelled(sound, Path(tmp) / "levelled.wav")
        inputs, maps, subtitles = ["-i", str(picture), "-i", str(sound)], ["-map", "0:v", "-map", "1:a"], []
        if entries:
            srt = Path(tmp) / "all.srt"
            srt.write_text("".join(f"{i}\n{timing}\n{text}\n\n" for i, (timing, text) in enumerate(entries, 1)))
            inputs, maps = inputs + ["-i", str(srt)], maps + ["-map", "2"]
            # A millisecond time base for the subtitles: otherwise ffmpeg gives the chapter track a
            # 1/48000000 one, any chapter longer than 44.7 s overflows it and players show wrong titles.
            subtitles = ["-c:s", "mov_text", "-time_base:s", "1/1000", "-metadata:s:s:0", "language=eng"]
            shutil.copyfile(srt, target.with_suffix(".srt"))
        else:
            print("no subtitles beside the renders; packaging the video without them")
        meta = Path(tmp) / "chapters.txt"
        meta.write_text(chapters(videos, starts, offset))
        chapter_input = len(inputs) // 2
        inputs, maps = inputs + ["-i", str(meta)], maps + ["-map_chapters", str(chapter_input)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, *maps, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        *subtitles, "-movflags", "+faststart", str(target)], check=True)
    index = target.with_suffix(".index.txt")
    index.write_text("\n".join(index_rows(videos, starts)) + "\n")

    data = probe(target)
    vid = next(s for s in data["streams"] if s["codec_type"] == "video")
    print(json.dumps({"file": shown(target), "from": [shown(v) for v in videos],
                      "duration_s": round(float(data["format"]["duration"]), 1),
                      "resolution": f"{vid['width']}x{vid['height']}",
                      "streams": sorted(s["codec_type"] for s in data["streams"]),
                      "subtitles": len(entries), "chapters": len(videos), "index": shown(index)}))


if __name__ == "__main__":
    main()
