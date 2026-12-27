#!/usr/bin/env bash
# Remove background noise from a speech recording, offline: runs clean_voice.py in a sandbox with
# no network and no access to the home directory beyond the model, the venv and the files named.
#
#   video clean IN.wav OUT.wav
set -euo pipefail

[ $# -eq 2 ] || { sed -n '2,5p' "$0"; exit 2; }
cache="${EXPLAINER_VIDEO_HOME:-$HOME/.cache/explainer-video}"
venv="$cache/venv-denoise"
models="$cache/models/deepfilternet3/DeepFilterNet3"
here="$(cd "$(dirname "$0")" && pwd)"
source="$(realpath "$1")"; out="$(realpath -m "$2")"
[ -x "$venv/bin/python" ] && [ -f "$models/config.ini" ] || { echo "denoiser not set up in $cache: run video setup-voice" >&2; exit 1; }
mkdir -p "$(dirname "$out")"

exec bwrap --unshare-all --die-with-parent \
    --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib /lib64 --symlink usr/bin /bin \
    --proc /proc --dev /dev --tmpfs /tmp --tmpfs "$HOME" \
    --ro-bind "$venv" "$venv" --ro-bind "$HOME/.local/share/uv" "$HOME/.local/share/uv" \
    --ro-bind "$models" /models --ro-bind "$here/clean_voice.py" /clean_voice.py \
    --ro-bind "$source" "/in.${source##*.}" --bind "$(dirname "$out")" /out --setenv HOME /tmp \
    "$venv/bin/python" -I /clean_voice.py "/in.${source##*.}" "/out/$(basename "$out")" /models
