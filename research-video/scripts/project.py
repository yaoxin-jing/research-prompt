"""Where the project is and where its videos go, for every explainer-video tool.

The project root is ``$EXPLAINER_VIDEO_ROOT``, else the nearest folder above the working
directory that holds ``explainer-video.toml``, else the git top level, else the working
directory. Its ``explainer-video.toml`` is optional (``explainer-video.example.toml`` in the
skill lists every key); without it the tools use the defaults below.

    python project.py out     # print the output folder (renders, audio, inspection sheets)
    python project.py root    # print the project root

Nothing here imports Manim, so the packaging tools load quickly.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tomllib
from pathlib import Path

CONFIG_NAME = "explainer-video.toml"


def find_root() -> Path:
    if env := os.environ.get("EXPLAINER_VIDEO_ROOT"):
        return Path(env).resolve()
    here = Path.cwd().resolve()
    for folder in (here, *here.parents):
        if (folder / CONFIG_NAME).is_file():
            return folder
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return Path(top.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return here


ROOT = find_root()
SETTINGS: dict = tomllib.loads((ROOT / CONFIG_NAME).read_text()) if (ROOT / CONFIG_NAME).is_file() else {}
OUT = ROOT / os.environ.get("EXPLAINER_VIDEO_OUT", SETTINGS.get("out", "previews/video"))  # keep it ignored by git
AUDIO = OUT / "audio"
VIDEOS = OUT / "videos"  # Manim's media_dir is OUT, so its renders land here
HOME = Path(os.environ.get("EXPLAINER_VIDEO_HOME", Path.home() / ".cache" / "explainer-video"))


def setting(section: str, key: str, default, env: str | None = None):
    """``[section] key`` from the project's settings, overridden by the environment variable ``env``."""
    if env and env in os.environ:
        value = os.environ[env]
        if isinstance(default, bool):
            return value.lower() not in ("0", "false", "no", "")
        return type(default)(value) if default is not None else value
    return SETTINGS.get(section, {}).get(key, default)


def shown(path: Path) -> str:
    """``path`` relative to the project root when it is inside it."""
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


if __name__ == "__main__":
    print({"out": OUT, "root": ROOT}[sys.argv[1] if len(sys.argv) > 1 else "out"])
