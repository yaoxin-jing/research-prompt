#!/usr/bin/env bash
# Set up the environment for narrated Manim explainers, once per machine (shared by every project):
# a venv with Manim and Kokoro (offline speech), Kokoro's model files and the sound kit, all outside the
# repository in ${EXPLAINER_VIDEO_HOME:-~/.cache/explainer-video}. Safe to re-run: it skips what
# is already there and ends with a version check.
#
# Needs uv, ffmpeg, a LaTeX installation (MathTex, and LuaLaTeX for a project's LaTeX palette) and the
# Cairo and Pango libraries.
set -euo pipefail

HOME_DIR="${EXPLAINER_VIDEO_HOME:-$HOME/.cache/explainer-video}"
RELEASE="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
SOUND_KIT="https://codeload.github.com/wyzowl/sfx-kit/tar.gz/92780e7ab0cdfb557497a988089c47f46e8c7412"  # CC0, pinned
mkdir -p "$HOME_DIR/models"

for tool in uv ffmpeg ffprobe latex lualatex dvisvgm; do
  command -v "$tool" >/dev/null || { echo "missing: $tool" >&2; exit 1; }
done

if [ ! -x "$HOME_DIR/venv/bin/python" ]; then
  uv venv --python 3.12 "$HOME_DIR/venv"
fi
VIRTUAL_ENV="$HOME_DIR/venv" uv pip install --python "$HOME_DIR/venv/bin/python" \
  manim kokoro-onnx soundfile >/dev/null

for file in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$HOME_DIR/models/$file" ] || curl -sSL -o "$HOME_DIR/models/$file" "$RELEASE/$file"
done

# Sound effects: the Wyzowl SFX Kit (320 CC0 sounds with sync points and levels), in its own folder.
if [ ! -s "$HOME_DIR/sfx/wyzowl-sfx-kit/sounds.json" ]; then
  mkdir -p "$HOME_DIR/sfx/wyzowl-sfx-kit"
  curl -sSL "$SOUND_KIT" | tar xz --strip-components=1 -C "$HOME_DIR/sfx/wyzowl-sfx-kit"
fi

"$HOME_DIR/venv/bin/python" - <<'EOF'
import manim, kokoro_onnx
print(f"manim {manim.__version__}, kokoro-onnx ready")
EOF
echo "venv: $HOME_DIR/venv"
