#!/usr/bin/env bash
# Speak TEXT in the voice of REFERENCE, offline: runs clone_voice.py in a sandbox with no network
# and no access to the home directory beyond the model, the venv and the three files named here,
# then removes any background noise the clone carried over (clean_voice.sh).
#
#   video clone REFERENCE.wav TEXT.txt OUT.wav [clone_voice.py options]
set -euo pipefail

[ $# -ge 3 ] || { sed -n '2,6p' "$0"; exit 2; }
cache="${EXPLAINER_VIDEO_HOME:-$HOME/.cache/explainer-video}"
venv="$cache/venv-clone"
models="$cache/models/chatterbox-pt-pt"
here="$(cd "$(dirname "$0")" && pwd)"
reference="$(realpath "$1")"; text="$(realpath "$2")"; out="$(realpath -m "$3")"; shift 3
[ -x "$venv/bin/python" ] && [ -f "$models/t3_pt_pt.safetensors" ] || { echo "cloning model not set up in $cache: run video setup-voice" >&2; exit 1; }
mkdir -p "$(dirname "$out")"

take="$(dirname "$out")/.clone-$$.wav"; trap 'rm -f "$take"' EXIT
bwrap --unshare-all --die-with-parent \
    --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib /lib64 --symlink usr/bin /bin \
    --proc /proc --dev /dev --tmpfs /tmp --tmpfs "$HOME" \
    --ro-bind "$venv" "$venv" --ro-bind "$HOME/.local/share/uv" "$HOME/.local/share/uv" \
    --ro-bind "$models" /models --ro-bind "$here/clone_voice.py" /clone_voice.py \
    --ro-bind "$reference" /reference.wav --ro-bind "$text" /text.txt --bind "$(dirname "$out")" /out \
    --setenv HOME /tmp --setenv HF_HUB_OFFLINE 1 --setenv TRANSFORMERS_OFFLINE 1 --setenv NUMBA_CACHE_DIR /tmp \
    --setenv TQDM_DISABLE 1 \
    "$venv/bin/python" -I /clone_voice.py /reference.wav /text.txt "/out/$(basename "$take")" --models /models "$@"
"$here/clean_voice.sh" "$take" "$out" 2>/dev/null
