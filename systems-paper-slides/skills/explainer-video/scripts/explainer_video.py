"""Shared pieces for narrated Manim explainers, in any project.

Subclass ``VoiceScene`` in a scene file and render it with ``video render`` (this folder's
``video`` script puts this module on the path and sends the renders to the project's output folder):

    from explainer_video import VoiceScene, colour, label

    class MyExplainer(VoiceScene):
        def construct(self):
            with self.voice("A sentence the narrator says.") as seconds:
                self.play(FadeIn(label("Hello")), run_time=1.0)
            self.finish()

What it provides:

- ``colour(name)``: a colour by name. With ``[palette] preamble`` in the project's
  ``explainer-video.toml``, every colour that preamble defines in LaTeX (xcolor names, palette
  files, ``\\colorlet`` aliases and mixes), resolved by LaTeX itself, so videos match the
  project's figures. xcolor's own pure primaries are left out unless the preamble redefines them.
  ``[colours]`` adds or overrides names with hex codes. Under both lies a small built-in palette
  of plain names (``ink``, ``grey``, ``pale``, ``failure``, ``blue``, ``orange``, ...).
  A hex code passes through. ``INK``, ``TEXT``, ``GREY``, ``PALE``, ``FAILURE`` and ``HIGHLIGHT``
  are the neutral roles, mapped to names by ``[roles]``.
- ``speak(text)``: offline Kokoro narration, cached by voice, speed and text in ``<out>/audio``.
  No text leaves the machine. ``[voice] voice`` / ``speed`` or ``EXPLAINER_VIDEO_VOICE`` /
  ``EXPLAINER_VIDEO_SPEED`` choose the voice (``af_heart``) and speed (1.0).
- ``VoiceScene.voice(text)``: one narration line as a block. The block's animations play while
  the line is spoken; the block then waits out the rest of the line. The line also becomes a
  subtitle (Manim writes an .srt beside the video). The audio starts ``lead`` seconds after the
  block, so a visual appears just before the narration names it.
- ``VoiceScene.play(..., sound=NAME)`` and ``VoiceScene.sound(NAME)``: sound effects from the CC0
  Wyzowl SFX Kit (``video setup`` fetches it), by the names in its ``catalogue.md``. Each lands on
  its sync point and sits under the narration at the level its metadata gives. ``[voice] sfx =
  false`` or ``EXPLAINER_VIDEO_SFX=0`` renders without effects, as does a machine without the kit.
- ``VoiceScene.finish()``: writes ``<out>/<Scene>-timing.json`` (each line's start, narration
  length and animation length) and prints the lines whose animations overran their narration,
  which leave silence in the video. Set ``chapter`` on the class (or in ``construct``) to name the
  scene's chapter in the final video.
"""

from __future__ import annotations

import contextlib
import difflib
import functools
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import soundfile as sf
import numpy as np
from manim import DL, UR, WHITE, MovingCameraScene, Scene, Text, VGroup, config
from manim.utils.exceptions import EndSceneEarlyException

from project import AUDIO, HOME, OUT, ROOT, SETTINGS, setting, shown

MODELS = HOME / "models"
SOUNDS = HOME / "sfx" / "wyzowl-sfx-kit"
SOUND_ON = setting("voice", "sfx", True, "EXPLAINER_VIDEO_SFX")
# The kit's levels assume narration at -16 LUFS. Scenes carry it about 3.5 dB lower until
# finish_video.py --loudness lifts the whole mix, so effects come down with it, and 2.5 dB further
# to stay on the quiet side of the kit's guidance: nobody hears the mix before the user does.
SOUND_TRIM_DB = setting("voice", "sfx_db", -6.0, "EXPLAINER_VIDEO_SFX_DB")
VOICE = setting("voice", "voice", "af_heart", "EXPLAINER_VIDEO_VOICE")
SPEED = setting("voice", "speed", 1.0, "EXPLAINER_VIDEO_SPEED")

config.background_color = setting("type", "background", WHITE)
config.frame_rate = 30

# ------------------------------------------------------------------ colour

# Used when the project names no palette, and for roles the project does not map.
BUILT_IN = {
    "ink": "#1F2328", "grey": "#8A8F98", "pale": "#E4E6EA", "failure": "#C0392B",
    "blue": "#3B6FB6", "orange": "#E08A2E", "green": "#4E9A5B", "purple": "#7D5BA6",
    "red": "#C0392B", "yellow": "#E3B23C", "black": "#000000", "white": "#FFFFFF",
}
ROLE_DEFAULTS = {"ink": "ink", "text": "ink", "grey": "grey", "pale": "pale", "failure": "failure", "highlight": "ink"}

# Lists every colour xcolor knows, as "name HEX" lines: in base.tsv before the preamble (xcolor's
# own names), in palette.tsv after it.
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


def latex_palette(preamble: str, texinputs: list[str]) -> dict[str, str]:
    """Every colour defined after ``preamble``, as hex, resolved by LuaLaTeX. Cached in
    ``<out>/palette.json`` until the preamble or a project file LaTeX read for it changes."""
    cache = OUT / "palette.json"
    key = hashlib.sha1(json.dumps([preamble, texinputs]).encode()).hexdigest()
    if cache.exists():
        data = json.loads(cache.read_text())
        if data.get("key") == key and all(Path(f).exists() and Path(f).stat().st_mtime == m for f, m in data["inputs"].items()):
            return data["colours"]
    folders = [str((ROOT / d).resolve()) for d in texinputs or ["."]]
    env = {**os.environ, "TEXINPUTS": os.pathsep.join(folders) + os.pathsep}  # the trailing separator keeps TeX's own paths
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "palette.tex").write_text(PALETTE_DOC.replace("@PREAMBLE@", preamble))
        run = subprocess.run(["lualatex", "-recorder", "-interaction=nonstopmode", "palette.tex"],
                             cwd=tmp, env=env, capture_output=True, text=True)
        table = Path(tmp) / "palette.tsv"
        if not table.exists() or not table.read_text().strip():
            raise SystemExit(f"[explainer_video] LaTeX could not load the palette preamble:\n{run.stdout[-1500:]}")

        def read(path: Path) -> dict[str, str]:
            return {name: "#" + code for name, code in (line.split() for line in path.read_text().splitlines() if line.strip())}

        # xcolor's own names (pure red, blue) are no one's palette: drop them unless the preamble redefines them.
        base = read(Path(tmp) / "base.tsv")
        colours = {name: code for name, code in read(table).items() if base.get(name) != code}
        inputs = {}
        for line in (Path(tmp) / "palette.fls").read_text().splitlines():
            if line.startswith("INPUT "):
                path = (Path(tmp) / line[6:]).resolve()
                if path.is_relative_to(ROOT):
                    inputs[str(path)] = path.stat().st_mtime
    OUT.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"key": key, "inputs": inputs, "colours": colours}, indent=1) + "\n")
    return colours


@functools.cache
def palette() -> dict[str, str]:
    """The project's colours by name: the built-in ones, then its LaTeX palette, then ``[colours]``."""
    colours = dict(BUILT_IN)
    if preamble := SETTINGS.get("palette", {}).get("preamble"):
        colours.update(latex_palette(preamble, SETTINGS["palette"].get("texinputs", [])))
    colours.update(SETTINGS.get("colours", {}))
    return colours


def colour(name: str) -> str:
    """A colour by its palette name (or a hex code, passed through), as a hex string."""
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", name):
        return name
    colours = palette()
    if name not in colours:
        near = difflib.get_close_matches(name, colours, n=5)
        raise KeyError(f"no colour {name!r} in the project's palette; close: {near}")
    return colours[name]


color = colour


def role(name: str) -> str:
    """A neutral role's colour: ``[roles] name`` in the project's settings, else the built-in one."""
    return colour(SETTINGS.get("roles", {}).get(name, ROLE_DEFAULTS[name]))


# Neutral roles, as the project's figures use them.
INK = role("ink")  # active edges, strokes
TEXT = role("text")
GREY = role("grey")  # secondary lines, inactive edges, notes, ghosts
PALE = role("pale")  # neutral fills
FAILURE = role("failure")
HIGHLIGHT = role("highlight")

# ------------------------------------------------------------------ text

FONT = setting("type", "font", "Inter")  # prose on screen; maths takes MathTex
MIN_SIZE = setting("type", "min_size", 18)  # smallest text that stays readable at 480p


def label(text: str, size: int = 20, fill: str | None = None, **kwargs) -> Text:
    """Screen text in the project's font, never below ``MIN_SIZE``."""
    return Text(text, font=FONT, font_size=max(size, MIN_SIZE), color=fill or TEXT, **kwargs)


def fit_width(mobject, margin: float = 0.5):
    """Shrink ``mobject`` to the frame width less ``margin`` on each side, if wider."""
    room = config.frame_width - 2 * margin
    if mobject.width > room:
        mobject.set_width(room)
    return mobject


# ------------------------------------------------------------------ parallel renders


def _own_svg_copies() -> None:
    """Manim reads every SVG (TikZ figures and its own LaTeX output alike) through a modified copy
    ``<name>_.svg`` that it writes next to the file and then deletes. Two renders that run at once
    and use the same figure or formula delete each other's copy and one of them fails. Here each
    process names its copy after itself, which is what makes ``video render-all`` safe."""
    from manim import SVGMobject

    if getattr(SVGMobject, "_own_copies", False):
        return
    plain = SVGMobject.generate_mobject

    def generate_mobject(self):
        get = self.get_file_path

        class Own(type(get())):
            def with_name(path, name):  # the one call Manim makes to name its copy
                return Path(path).with_name(f".{os.getpid()}-{name}")

        self.get_file_path = lambda: Own(get())
        try:
            return plain(self)
        finally:
            del self.get_file_path

    SVGMobject.generate_mobject = generate_mobject
    SVGMobject._own_copies = True


_own_svg_copies()


# ------------------------------------------------------------------ the project's TikZ figures


class TikzFigure(VGroup):
    """One of the project's TikZ figures, as Manim paths that look exactly as in the document, with
    its named nodes' positions (see ``tikz_figure.py``).

        fig = TikzFigure("paper/figures/overview.tex", width=13)
        fig.point("worker-1")               # a node's centre, in scene coordinates
        fig.point("worker-1", "ne")         # its north-east corner ("sw", "ne", "c", or "n", "s", "e", "w")
        fig.box("manager")                  # (south-west, north-east) of a node
        fig.within("manager")               # the figure's paths inside that node: a layer to reveal or move
        fig.within((0.6, 0, 1, 1))          # or inside a box in fractions of the figure (x0, y0, x1, y1)

    Every path stays a submobject, so parts can be faded, recoloured or removed. The positions follow
    the figure when it is moved or scaled. ``before`` is LaTeX set before the figure (a switch the
    figure reads); figures with different ``before`` are compiled separately under ``name``.
    """

    def __init__(self, source: str, width: float | None = None, height: float | None = None,
                 name: str | None = None, before: str = "", **kwargs):
        from manim import SVGMobject

        from tikz_figure import MARK, compile_figure

        svg, nodes = compile_figure(Path(source), name, before)
        data = json.loads(nodes.read_text())
        self.nodes: dict[str, dict] = data["nodes"]
        self.size_pt = data["@size_pt"]
        paths = SVGMobject(str(svg), stroke_width=None, should_center=False, use_svg_cache=False)
        # Each top-level picture k drew a marker on its bounding box in rgb(1, 2, 3 + k).
        frames: dict[int, object] = {}
        for m in paths.family_members_with_points():
            hexcode = m.get_stroke_color().to_hex().lower()
            if m.get_stroke_opacity() > 0 and hexcode[:5] == MARK[:5] and int(hexcode[5:], 16) >= 3:
                frames[int(hexcode[5:], 16) - 3] = m
                m.set_stroke(opacity=0).set_fill(opacity=0)
        if not frames:
            raise ValueError(f"no bounding-box marker in {svg}")
        self._frames = frames  # they stay submobjects (invisible), so they move and scale with the figure
        self._frame = frames[min(frames)]
        super().__init__(*paths.submobjects, **kwargs)
        self.center()
        if width:
            self.scale(width / self.width)
        elif height:
            self.scale(height / self.height)
        self.pt = self._frame.width / self.size_pt[0]  # scene units per TeX point

    def _at(self, fx: float, fy: float, picture: int | None = None) -> np.ndarray:
        frame = self._frame if picture is None else self._frames[picture]
        sw, ne = frame.get_corner(DL), frame.get_corner(UR)
        return np.array([sw[0] + fx * (ne[0] - sw[0]), sw[1] + fy * (ne[1] - sw[1]), 0.0])

    def point(self, name: str, anchor: str = "c") -> np.ndarray:
        node = self.nodes[name]
        (x0, y0), (x1, y1), (cx, cy) = node["sw"], node["ne"], node["c"]
        fx, fy = {"c": (cx, cy), "sw": (x0, y0), "ne": (x1, y1), "nw": (x0, y1), "se": (x1, y0),
                  "n": (cx, y1), "s": (cx, y0), "e": (x1, cy), "w": (x0, cy)}[anchor]
        return self._at(fx, fy, node.get("picture", 0))

    def box(self, name: str) -> tuple[np.ndarray, np.ndarray]:
        return self.point(name, "sw"), self.point(name, "ne")

    def frac(self, fx: float, fy: float, picture: int | None = None) -> np.ndarray:
        """A point given as fractions of a picture's bounding box (x from the left, y from the
        bottom); ``picture`` picks one of several side by side (``self.pictures`` lists them,
        left to right; default the first)."""
        return self._at(fx, fy, picture)

    @property
    def pictures(self) -> list[int]:
        """The figure's top-level pictures' indices, in drawing order (``frac``'s ``picture``)."""
        return sorted(self._frames)

    def within(self, region, pad: float = 0.0, exclude=(), picture: int | None = None) -> VGroup:
        """The paths whose centres lie inside ``region``: a node name, a list of node names (their
        union box), or (x0, y0, x1, y1) in fractions of the figure. ``pad`` widens it, in scene units."""
        if isinstance(region, str):
            region = [region]
        if isinstance(region[0], str):
            corners = [c for n in region for c in self.box(n)]
            lo = np.min(corners, axis=0) - pad
            hi = np.max(corners, axis=0) + pad
        else:
            lo, hi = self._at(region[0], region[1], picture) - pad, self._at(region[2], region[3], picture) + pad
        skip = {id(m) for group in exclude for m in group.get_family()}
        frames = {id(f) for f in self._frames.values()}
        return VGroup(*[m for m in self.submobjects if id(m) not in frames and id(m) not in skip
                        and np.all(m.get_center()[:2] >= lo[:2]) and np.all(m.get_center()[:2] <= hi[:2])])

    def names(self, prefix: str = "") -> list[str]:
        return sorted(n for n in self.nodes if n.startswith(prefix))


# ------------------------------------------------------------------ speech and sound

_kokoro = None


def speak(text: str) -> tuple[Path, float]:
    """The narration of ``text`` as a cached WAV file, and its length in seconds."""
    key = hashlib.sha1(f"{VOICE}|{SPEED}|{text}".encode()).hexdigest()[:16]
    path = AUDIO / f"{key}.wav"
    if not path.exists():
        global _kokoro
        if _kokoro is None:
            from kokoro_onnx import Kokoro

            _kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
        lang = "en-gb" if VOICE.startswith("b") else "en-us"
        samples, rate = _kokoro.create(text, voice=VOICE, speed=SPEED, lang=lang)
        AUDIO.mkdir(parents=True, exist_ok=True)
        sf.write(path, samples, rate)
    info = sf.info(path)
    return path, info.frames / info.samplerate


def whole_frames(seconds: float) -> float:
    """``seconds`` rounded to a whole number of frames, at least one."""
    return max(round(seconds * config.frame_rate), 1) / config.frame_rate


@functools.cache
def sound_kit() -> dict[str, dict]:
    """The sound kit's entries by name; empty when effects are off or the kit is not installed."""
    index = SOUNDS / "sounds.json"
    if not SOUND_ON:
        return {}
    if not index.exists():
        print(f"[explainer_video] no sound kit in {SOUNDS}: rendering without effects (video setup fetches it)")
        return {}
    return {entry["id"]: entry for entry in json.loads(index.read_text())["sounds"]}


def line_range() -> tuple[int, int | None] | None:
    """The narration lines to render, from ``EXPLAINER_VIDEO_LINES`` (``video render --lines`` and
    ``video still --line`` set it): "5-7", "5" (one line), "5-" (to the end), "-3" (from the start)."""
    spec = os.environ.get("EXPLAINER_VIDEO_LINES", "").strip()
    if not spec:
        return None
    first, dash, last = spec.partition("-")
    if not dash:
        last = first
    return (int(first) if first else 1, int(last) if last else None)


class VoiceScene(Scene):
    """A scene narrated line by line with ``voice`` blocks."""

    lead = 0.25  # seconds between a block's first visual and its narration
    chapter: str | None = None  # the scene's chapter name in the final video; default: its class name
    gap = 0.35  # silence after each line

    def setup(self):
        self._timing: list[dict] = []
        self._line = 0  # narration lines begun so far
        self._slice = line_range()  # (first, last) when only some lines are rendered, else None
        self._slice_start = 0.0
        if self._slice and self._slice[0] > 1:
            self._skipping(True)  # run the lines before the slice without drawing them

    def _skipping(self, on: bool):
        self.renderer._original_skipping_status = on
        self.renderer.skip_animations = on

    @contextlib.contextmanager
    def voice(self, text: str, subtitle: str | None = None, lead: float | None = None):
        """Speak ``text`` while the block's animations play; ``subtitle`` replaces it on screen
        captions when the spoken form differs (numbers read out, symbols named)."""
        lead = self.lead if lead is None else lead
        path, seconds = speak(text)
        self._line += 1
        line, part = self._line, self._slice
        if part and line == part[0]:
            self._skipping(False)
            self._slice_start = self.renderer.time
        if not part:  # a slice is for looking at: it has no sound, and its clock starts at its first line
            self.add_sound(str(path), time_offset=lead)
            self.add_subcaption(subtitle or text, duration=seconds, offset=lead)
        start = self.renderer.time
        yield seconds
        used = self.renderer.time - start
        self._timing.append(
            {"start_s": round(start - self._slice_start, 2), "narration_s": round(lead + seconds, 2),
             "animation_s": round(used, 2), "text": subtitle or text, "audio": path.name, "line": line,
             "chapter": self.chapter or type(self).__name__}
        )
        self.wait(max(lead + seconds - used, 0.0) + self.gap)
        if part and part[1] is not None and line == part[1]:
            self.finish()
            raise EndSceneEarlyException  # Manim ends the scene here and writes what was rendered

    def add_sound(self, sound_file, time_offset: float = 0.0, gain: float | None = None, **kwargs):
        """``Scene.add_sound``, which drops a sound added just after an animation that Manim took
        from its render cache: the renderer's skip flag stays set until the next ``play``, so a
        re-render loses narration lines without an error. This skips only when the render itself does."""
        if self.renderer._original_skipping_status:
            return
        self.renderer.file_writer.add_sound(str(sound_file), self.renderer.time + time_offset, gain, **kwargs)

    def sound(self, name: str, moment: float = 0.0, gain: float = 0.0):
        """Play the kit effect ``name`` so that its sync point lands ``moment`` seconds from now,
        ``gain`` dB from the level its metadata gives under narration."""
        kit = sound_kit()
        if not kit:
            return
        entry = kit[name]  # a misspelt name fails here
        self.add_sound(str(SOUNDS / entry["file"]), time_offset=max(moment - entry["sync"]["at"], 0.0),
                       gain=entry["under_voiceover_db"] + SOUND_TRIM_DB + gain)

    def play(self, *animations, sound=None, **kwargs):
        """``Scene.play``, with ``sound``: a kit effect for this animation, or a list of them. A bare
        name lands where its kind belongs (a whoosh on the middle of the move, a build-up on its end,
        anything else on its start); ``(name, moment)`` or ``(name, moment, gain)`` places it
        ``moment`` seconds into the animation."""
        if "run_time" in kwargs:
            kwargs["run_time"] = whole_frames(kwargs["run_time"]) - 1e-6  # see ``wait``
        kit = sound_kit()
        for cue in ([sound] if isinstance(sound, (str, tuple)) else sound or []) if kit else []:
            name, moment, gain = (cue, None, 0.0) if isinstance(cue, str) else (*cue, 0.0)[:3]
            if moment is None:
                moment = {"move-peak": 0.5, "arrival": 1.0}.get(kit[name]["sync"]["meets"], 0.0) * kwargs.get("run_time", 1.0)
            self.sound(name, moment, gain)
        super().play(*animations, **kwargs)

    def wait(self, duration: float = 1.0, **kwargs):
        """``Scene.wait`` for a whole number of frames, as ``play`` does for ``run_time``. Sounds are
        placed on Manim's clock, which advances by the frames written for an animation it renders
        and by the exact duration for one it takes from its cache. With durations that are not
        whole frames the two differ, and a cached re-render drifts its sound against its picture.
        (A wait writes ``floor`` frames and an animation ``ceil``, hence the opposite nudges.)"""
        super().wait(whole_frames(duration) + 1e-6, **kwargs)

    def finish(self):
        """Report the narration timing: write it as JSON and print the lines that overran."""
        OUT.mkdir(parents=True, exist_ok=True)
        if self._slice:
            # The report of a slice goes beside the full draft's, under the slice's own name, and
            # holds only the lines it rendered: ``inspect`` then samples the slice correctly.
            first, last = self._slice
            name = Path(str(config.output_file)).stem if config.output_file else f"{type(self).__name__}-lines"
            lines = [t for t in self._timing if t["line"] >= first and (last is None or t["line"] <= last)]
            path = OUT / f"{name}-timing.json"
            path.write_text(json.dumps(lines, indent=1) + "\n")
            print(f"[explainer_video] lines {first}-{last or 'end'} only; timing in {shown(path)}")
            return
        path = OUT / f"{type(self).__name__}-timing.json"
        path.write_text(json.dumps(self._timing, indent=1) + "\n")
        (OUT / f"{type(self).__name__}-length.txt").write_text(f"{self.renderer.time:.4f}\n")  # the clock, for finish_video
        over = [line for line in self._timing if line["animation_s"] > line["narration_s"] + 0.5]
        for line in over:
            extra = line["animation_s"] - line["narration_s"]
            print(f"[explainer_video] {extra:.1f} s of silence at {line['start_s']:.1f} s: {line['text'][:60]}")
        print(f"[explainer_video] timing in {shown(path)}; {len(over)} line(s) overran")


class CameraVoiceScene(VoiceScene, MovingCameraScene):
    """A ``VoiceScene`` whose camera can move and zoom (``self.camera.frame``), to show a whole
    figure and then one of its parts. Size native labels to the frame they are seen in."""
